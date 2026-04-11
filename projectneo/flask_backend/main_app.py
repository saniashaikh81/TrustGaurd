from flask import Flask, request, jsonify
from flask_cors import CORS
import os, pickle, re, json, base64
import speech_recognition as sr
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
CORS(app)  # allow all origins, no credentials needed

BASE = os.path.dirname(__file__)

TEXT_MODEL  = pickle.load(open(os.path.join(BASE, 'text-scam-project',  'model.pkl'),      'rb'))
TEXT_VEC    = pickle.load(open(os.path.join(BASE, 'text-scam-project',  'vectorizer.pkl'), 'rb'))
AUDIO_MODEL = pickle.load(open(os.path.join(BASE, 'audio-scam-project', 'model.pkl'),      'rb'))
AUDIO_VEC   = pickle.load(open(os.path.join(BASE, 'audio-scam-project', 'vectorizer.pkl'), 'rb'))

UPLOAD_FOLDER = os.path.join(BASE, 'uploads')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

groq_client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

GROQ_SYSTEM = """You are TrustGuard AI, an expert in detecting fake, AI-generated, and manipulated images.
Respond ONLY with a valid JSON object in this exact format (no markdown, no extra text):
{
  "verdict": "Likely AI-Generated",
  "confidence": 72,
  "risk_level": "high",
  "reasons": [
    {"title": "Reason title", "detail": "Detailed explanation."}
  ],
  "suggestion": {"title": "Suggestion title", "body": "Suggestion body."},
  "ml_note": "Additional technical note."
}
Verdict must be one of: "Likely AI-Generated", "Likely Manipulated", "Suspicious", "Needs Verification", "Appears Authentic".
risk_level: "high" for AI-Generated/Manipulated, "medium" for Suspicious, "low" for others.
confidence: number between 15 and 89. Give 2-3 reasons. Return ONLY JSON."""

keyword_weights = {
    "otp": 40, "password": 35, "verify": 20, "urgent": 25, "immediately": 20,
    "win": 25, "lottery": 30, "prize": 25, "free": 20, "offer": 15,
    "reward": 20, "click": 25, "link": 25, "bank": 15, "account": 15,
    "money": 20, "delivery": 20, "delivered": 20, "prepaid": 25,
    "courier": 15, "order": 10, "send money": 50, "transfer money": 50,
    "upi": 35, "pay now": 40, "account blocked": 45, "verify account": 40,
    "legal action": 45, "last warning": 40, "suspended": 40,
}

def text_score(text):
    low = text.lower()
    score, words = 0, []
    for w, wt in keyword_weights.items():
        if w in low:
            score += wt; words.append(w)
    extra = 0
    if re.search(r'\d{10}', text): extra += 20; words.append("phone number")
    if "delivery" in low and "prepaid" in low: extra += 30; words.append("delivery+prepaid")
    return min(score + extra, 100), words

def text_level(prediction, score):
    if str(prediction) == '1' or score >= 70: return "scam"
    if score >= 35: return "suspicious"
    return "safe"

def result_label(level, kind="text"):
    labels = {
        "text":  {"scam": "🚨 Scam Message Detected", "suspicious": "⚠️ Suspicious Message", "safe": "✅ Safe Message"},
        "audio": {"scam": "🚨 Scam Audio Detected",   "suspicious": "⚠️ Suspicious Audio",   "safe": "✅ Safe Audio"},
    }
    return labels[kind][level]

def reason_text(words, level):
    if not words: return "No strong suspicious patterns detected."
    if level == "scam": return f"Contains risky elements like: {', '.join(words[:3])}."
    if level == "suspicious": return f"Shows indicators like: {', '.join(words[:2])}. Be cautious."
    return "Message appears normal."

def reason_audio(level):
    if level == "scam":      return "Audio contains high-risk patterns like urgency, sensitive requests, or financial instructions."
    if level == "suspicious": return "Audio contains uncertain or slightly risky instructions that should be verified."
    return "Audio appears normal without strong scam indicators."

def actions(level):
    if level == "scam":
        return ["Do not share OTP or personal information", "Avoid clicking any links",
                "Verify from official sources", "Report this immediately"]
    if level == "suspicious":
        return ["Be cautious before taking action", "Verify the sender", "Avoid unknown links"]
    return []

@app.route('/')
def home():
    return "TrustGuard API Running ✅"

@app.route('/predict_text', methods=['POST'])
def predict_text():
    data = request.get_json()
    user_input = (data or {}).get('text', '').strip()
    if not user_input:
        return jsonify({'error': 'No text provided'}), 400
    vec          = TEXT_VEC.transform([user_input])
    prediction   = TEXT_MODEL.predict(vec)[0]
    score, words = text_score(user_input)
    level        = text_level(prediction, score)
    confidence   = min(60 + score, 100)
    return jsonify({
        'result': result_label(level, "text"), 'reason': reason_text(words, level),
        'actions': actions(level), 'score': score, 'confidence': confidence, 'user_input': user_input,
    })

@app.route('/upload_audio', methods=['POST'])
def upload_audio():
    if 'audio' not in request.files:
        return jsonify({'error': 'No audio file uploaded'}), 400
    file = request.files['audio']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    filepath = os.path.join(UPLOAD_FOLDER, file.filename)
    file.save(filepath)
    recognizer = sr.Recognizer()
    try:
        with sr.AudioFile(filepath) as source:
            audio_data = recognizer.record(source)
        text = recognizer.recognize_google(audio_data)
    except Exception:
        return jsonify({'error': 'Could not understand audio. Please upload a clear WAV/FLAC file.'}), 400
    text = text.lower()
    audio_patterns = {
        "otp": 50, "password": 45, "bank account": 40, "verify now": 40,
        "send otp": 50, "account blocked": 45, "urgent": 35, "immediately": 30,
        "send money": 50, "transfer money": 50, "payment required": 40,
        "upi": 35, "prize": 30, "lottery": 40, "click link": 40,
        "call me": 25, "call this number": 35, "verify account": 40,
        "delivery": 25, "prepaid": 35, "suspended": 40, "legal action": 45,
    }
    rule_score = 0
    for pattern, weight in audio_patterns.items():
        if pattern in text: rule_score += weight
    vec        = AUDIO_VEC.transform([text])
    prediction = AUDIO_MODEL.predict(vec)[0]
    score      = min(20 + (int(prediction) * 40) + rule_score, 100)
    if score >= 70:   level = "scam"
    elif score >= 40: level = "suspicious"
    else:             level = "safe"
    confidence = min(60 + score, 100)
    return jsonify({
        'result': result_label(level, "audio"), 'reason': reason_audio(level),
        'actions': actions(level), 'score': score, 'confidence': confidence, 'user_input': text,
    })

@app.route('/chat', methods=['POST'])
def chat():
    data = request.get_json()
    messages = data.get('messages', [])
    if not messages:
        return jsonify({'error': 'No messages provided'}), 400
    try:
        response = groq_client.chat.completions.create(
            model="llama-3.1-8b-instant",  # ✅ correct model name
            messages=[{
                "role": "system",
                "content": "You are TrustGuard AI, an expert in scam detection, fraud prevention, phishing, and online safety. Reply in the same language the user uses (Hindi/English/Hinglish). Be concise, friendly, and clear. Keep replies under 150 words."
            }] + messages,
            temperature=0.7,
            max_tokens=300
        )
        reply = response.choices[0].message.content
        return jsonify({'reply': reply})
    except Exception as e:
        import traceback
        traceback.print_exc()  # shows exact error in Flask terminal
        return jsonify({'error': str(e)}), 500
@app.route('/analyze_image', methods=['POST'])
def analyze_image():
    try:
        file = request.files.get('image')
        if not file:
            return jsonify({'error': 'No image uploaded'}), 400
        img_bytes = file.read()
        mime      = file.content_type or 'image/jpeg'
        b64       = base64.b64encode(img_bytes).decode('utf-8')
        data_url  = f"data:{mime};base64,{b64}"
        response = groq_client.chat.completions.create(
            model="meta-llama/llama-4-scout-17b-16e-instruct",
            messages=[
                {"role": "system", "content": GROQ_SYSTEM},
                {"role": "user", "content": [
                    {"type": "image_url", "image_url": {"url": data_url}},
                    {"type": "text", "text": "Analyze this image. Return ONLY the JSON object."}
                ]}
            ],
            temperature=0.3,
            max_tokens=1024
        )
        raw = response.choices[0].message.content.strip()
        if "```" in raw:
            for part in raw.split("```"):
                if part.startswith("json"): raw = part[4:].strip(); break
                elif "{" in part:           raw = part.strip();     break
        start, end = raw.find('{'), raw.rfind('}')
        if start != -1 and end != -1:
            raw = raw[start:end+1]
        return jsonify(json.loads(raw))
    except json.JSONDecodeError:
        return jsonify({
            "verdict": "Needs Verification", "confidence": 35, "risk_level": "medium",
            "reasons": [
                {"title": "Analysis incomplete", "detail": "AI returned unexpected response. Try again."},
                {"title": "Manual review recommended", "detail": "Automated analysis was inconclusive."}
            ],
            "suggestion": {"title": "Try again", "body": "Re-upload the image and try again."},
            "ml_note": "A dedicated image forensics tool may yield better results."
        })
    except Exception as e:
        err = str(e)
        if "rate_limit" in err or "429" in err:
            return jsonify({'error': 'Rate limit hit. Wait 10 seconds and retry.'}), 429
        if "api_key" in err or "401" in err:
            return jsonify({'error': 'Invalid Groq API key. Check your .env file.'}), 401
        return jsonify({'error': err}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000, host='0.0.0.0')