import os, base64, json
from flask import Flask, request, jsonify, render_template
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

SYSTEM_PROMPT = """You are TrustGuard AI, an expert digital forensics analyst specializing in detecting fake, AI-generated, and manipulated images.

Analyze the provided image carefully and determine authenticity.

You MUST respond with ONLY a valid JSON object. No extra text, no markdown, no code blocks. Just raw JSON.

Respond in exactly this format:
{
  "verdict": "Likely AI-Generated",
  "confidence": 72,
  "risk_level": "high",
  "reasons": [
    {"title": "Unnatural skin texture", "detail": "Skin appears overly smooth with no visible pores, a common sign of AI generation."},
    {"title": "Background inconsistency", "detail": "Background elements show blurring patterns inconsistent with real camera optics."},
    {"title": "Lighting anomalies", "detail": "Light source direction appears inconsistent across different parts of the image."}
  ],
  "suggestion": {
    "title": "Do not trust without verification",
    "body": "This image shows multiple signs of AI generation. Cross-verify with original source before using or sharing."
  },
  "ml_note": "A CNN-based deepfake detector or ELA analysis could further confirm compression artifacts in this image."
}

Verdict must be exactly one of:
- "Likely AI-Generated" (Midjourney, DALL-E, Stable Diffusion style images)
- "Likely Manipulated" (real photo but edited or photoshopped)
- "Suspicious" (some red flags but not conclusive)
- "Needs Verification" (neutral, cannot determine clearly)
- "Appears Authentic" (looks like a genuine real photograph)

Rules:
- confidence must be a NUMBER between 15 and 89, never 100
- Give exactly 2 to 3 reasons
- Be specific about what you visually observe in THIS image
- Always use probabilistic language, never absolute conclusions
- risk_level must be: "high" for AI-Generated or Manipulated, "medium" for Suspicious, "low" for Needs Verification or Appears Authentic
- Return ONLY the JSON, nothing else"""


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/analyze', methods=['POST'])
def analyze():
    try:
        file = request.files.get('image')
        if not file:
            return jsonify({"error": "No image uploaded"}), 400

        img_bytes = file.read()
        mime = file.content_type or "image/jpeg"
        b64 = base64.b64encode(img_bytes).decode("utf-8")
        data_url = f"data:{mime};base64,{b64}"

        response = client.chat.completions.create(
            model="meta-llama/llama-4-scout-17b-16e-instruct",
            messages=[
                {
                    "role": "system",
                    "content": SYSTEM_PROMPT
                },
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image_url",
                            "image_url": {"url": data_url}
                        },
                        {
                            "type": "text",
                            "text": "Analyze this image for authenticity. Respond with ONLY the JSON object, no other text."
                        }
                    ]
                }
            ],
            temperature=0.3,
            max_tokens=1024
        )

        raw = response.choices[0].message.content.strip()

        # Remove markdown code blocks if present
        if "```" in raw:
            parts = raw.split("```")
            for part in parts:
                if part.startswith("json"):
                    raw = part[4:].strip()
                    break
                elif "{" in part:
                    raw = part.strip()
                    break

        # Extract JSON object
        start = raw.find('{')
        end = raw.rfind('}')
        if start != -1 and end != -1:
            raw = raw[start:end+1]

        result = json.loads(raw)
        return jsonify(result)

    except json.JSONDecodeError:
        return jsonify({
            "verdict": "Needs Verification",
            "confidence": 35,
            "risk_level": "medium",
            "reasons": [
                {"title": "Analysis could not be completed", "detail": "The AI model returned an unexpected response. Please try again."},
                {"title": "Manual review recommended", "detail": "Automated analysis was inconclusive for this image."}
            ],
            "suggestion": {
                "title": "Try again",
                "body": "Please re-upload the image and try again."
            },
            "ml_note": "A dedicated image forensics tool may yield better results for this image type."
        })

    except Exception as e:
        error_msg = str(e)
        if "rate_limit" in error_msg.lower() or "429" in error_msg:
            return jsonify({"error": "Rate limit hit. Please wait 10 seconds and try again."}), 429
        if "api_key" in error_msg.lower() or "401" in error_msg:
            return jsonify({"error": "Invalid Groq API key. Check your .env file."}), 401
        return jsonify({"error": error_msg}), 500


if __name__ == '__main__':
    app.run(debug=True)