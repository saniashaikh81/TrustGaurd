from flask import Flask, render_template, request, redirect, url_for
import pickle
import os
import json
import speech_recognition as sr

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'

model = pickle.load(open("model.pkl", "rb"))
vectorizer = pickle.load(open("vectorizer.pkl", "rb"))

MEMORY_FILE = "memory.json"

# ---------------- MEMORY ----------------
def load_memory():
    try:
        with open(MEMORY_FILE, "r") as f:
            return json.load(f)
    except:
        return []

def save_memory(data):
    with open(MEMORY_FILE, "w") as f:
        json.dump(data, f, indent=4)

# ---------------- CLEAN TEXT ----------------
def clean_text(text):
    return text.lower()

# ---------------- STRONG RULE ENGINE ----------------
def rule_boost(text):
    text = text.lower()
    score = 0

    scam_patterns = {
        # HIGH RISK
        "otp": 50,
        "password": 45,
        "bank account": 40,
        "verify now": 40,
        "send otp": 50,
        "account blocked": 45,
        "urgent": 35,
        "immediately": 30,

        # MONEY FRAUD
        "send money": 50,
        "transfer money": 50,
        "payment required": 40,
        "pay now": 40,
        "upi": 35,
        "reward": 30,
        "prize": 30,
        "win": 30,
        "lottery": 40,

        # LINK / ACTION
        "click link": 40,
        "click here": 35,
        "open link": 35,
        "download now": 30,

        # SOCIAL ENGINEERING
        "call me": 25,
        "call this number": 35,
        "confirm now": 30,
        "verify account": 40,

        # DELIVERY SCAM
        "delivery": 25,
        "courier": 25,
        "package": 25,
        "prepaid": 35,
        "address issue": 30,

        # FEAR BASED
        "suspended": 40,
        "blocked": 40,
        "legal action": 45,
        "last warning": 40
    }

    for word, weight in scam_patterns.items():
        if word in text:
            score += weight

    return score

# ---------------- REASON ----------------
def generate_reason(text, level):
    if level == "scam":
        return "This audio contains high-risk patterns like urgency, sensitive requests, or financial instructions."
    elif level == "suspicious":
        return "This audio contains uncertain or slightly risky instructions that should be verified."
    else:
        return "This audio appears normal without strong scam indicators."

# ---------------- ACTIONS ----------------
def get_actions(level):
    if level == "scam":
        return [
            "Do not share OTP or personal details",
            "Avoid clicking links or calling unknown numbers",
            "Verify through official sources",
            "Report this message"
        ]
    elif level == "suspicious":
        return [
            "Be cautious",
            "Verify before taking action",
            "Avoid unknown links or calls"
        ]
    return []

# ---------------- SPEECH TO TEXT ----------------
def speech_to_text(audio_path):
    recognizer = sr.Recognizer()
    with sr.AudioFile(audio_path) as source:
        audio = recognizer.record(source)

    try:
        text = recognizer.recognize_google(audio)
    except:
        text = "Could not understand audio"

    return text

# ---------------- MAIN ROUTE ----------------
@app.route("/", methods=["GET", "POST"])
def home():
    if request.method == "POST":

        if 'audio' not in request.files:
            return render_template("index.html", error="Please upload audio")

        file = request.files['audio']

        if file.filename == "":
            return render_template("index.html", error="Please upload audio")

        filepath = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
        file.save(filepath)

        # AUDIO → TEXT
        text = speech_to_text(filepath)

        if text == "Could not understand audio":
            return render_template("index.html", error="Audio not clear")

        text = clean_text(text)

        memory = load_memory()

        # MEMORY CHECK
        for item in memory:
            if item["text"] == text and item["confidence"] >= 80:
                return render_template(
                    "index.html",
                    result=item["result"],
                    reason="Learned from previous feedback.",
                    actions=get_actions("scam" if "Scam" in item["result"] else "safe"),
                    score=item["score"],
                    confidence=item["confidence"],
                    user_input=text
                )

        # ML PREDICTION
        vec = vectorizer.transform([text])
        prediction = model.predict(vec)[0]

        # RULE BOOST
        rule_score = rule_boost(text)

        # FINAL SCORE
        score = 20 + (prediction * 40) + rule_score
        score = min(score, 100)

        # CLASSIFICATION
        if score >= 70:
            level = "scam"
            result = "🚨 Scam Audio Detected"
        elif score >= 40:
            level = "suspicious"
            result = "⚠️ Suspicious Audio"
        else:
            level = "safe"
            result = "✅ Safe Audio"

        confidence = min(60 + score, 100)

        reason = generate_reason(text, level)
        actions = get_actions(level)

        return render_template(
            "index.html",
            result=result,
            reason=reason,
            actions=actions,
            score=score,
            confidence=confidence,
            user_input=text
        )

    return render_template("index.html")

# ---------------- FEEDBACK ----------------
@app.route("/feedback", methods=["POST"])
def feedback():
    text = request.form["text"]
    result = request.form["result"]
    confidence = int(request.form["confidence"])
    score = int(request.form["score"])
    correct = request.form["correct"]

    memory = load_memory()
    save_flag = False

    if confidence >= 85:
        save_flag = True
    elif 50 <= confidence < 85:
        if correct == "yes":
            save_flag = True

    if save_flag:
        memory.append({
            "text": text,
            "result": result,
            "confidence": confidence,
            "score": score
        })
        save_memory(memory)

    if correct == "yes":
        message = "Thanks for your response"
    else:
        if confidence >= 85:
            message = "System was more accurate"
        else:
            message = "Thanks for your feedback"

    return render_template("index.html", feedback_msg=message)

if __name__ == "__main__":
    app.run(debug=True)