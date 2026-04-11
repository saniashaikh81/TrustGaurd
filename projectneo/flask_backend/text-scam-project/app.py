from flask import Flask, render_template, request, redirect, url_for
import pickle
import re
import json

app = Flask(__name__)

model = pickle.load(open("model.pkl", "rb"))
vectorizer = pickle.load(open("vectorizer.pkl", "rb"))

MEMORY_FILE = "memory.json"

def load_memory():
    try:
        with open(MEMORY_FILE, "r") as f:
            return json.load(f)
    except:
        return []

def save_memory(data):
    with open(MEMORY_FILE, "w") as f:
        json.dump(data, f, indent=4)

keyword_weights = {
    "otp": 40, "password": 35, "verify": 20,
    "urgent": 25, "immediately": 20,
    "win": 25, "lottery": 30, "prize": 25,
    "free": 20, "offer": 15, "reward": 20,
    "click": 25, "link": 25,
    "bank": 15, "account": 15, "money": 20,
    "delivery": 20, "delivered": 20, "prepaid": 25,
    "courier": 15, "order": 10
}

def analyze_text(text):
    text_lower = text.lower()
    score = 0
    words = []

    for word, weight in keyword_weights.items():
        if word in text_lower:
            score += weight
            words.append(word)

    return min(score, 100), words

def detect_patterns(text):
    extra = 0
    flags = []

    if re.search(r'\d{10}', text):
        extra += 20
        flags.append("phone number")

    if "delivery" in text.lower() and "prepaid" in text.lower():
        extra += 30
        flags.append("delivery + prepaid pattern")

    return extra, flags

def generate_reason(words, level):
    if not words:
        return "No strong suspicious patterns detected."

    if level == "scam":
        return f"This message contains risky elements like {', '.join(words[:3])} which are commonly used in scams."
    elif level == "suspicious":
        return f"This message shows indicators like {', '.join(words[:2])} which may require caution."
    else:
        return "This message appears normal with no major scam indicators."

def get_actions(level):
    if level == "scam":
        return [
            "Do not share OTP or personal information",
            "Avoid clicking any links",
            "Verify from official sources",
            "Report the message"
        ]
    elif level == "suspicious":
        return [
            "Be cautious before taking action",
            "Verify the sender",
            "Avoid unknown links"
        ]
    return []

@app.route("/", methods=["GET", "POST"])
def home():
    if request.method == "POST":
        user_input = request.form["text"]

        if user_input.strip() == "":
            return render_template("index.html", error="Please enter a message")

        memory = load_memory()

        for item in memory:
            if item["text"] == user_input and item["confidence"] >= 80:
                return render_template(
                    "index.html",
                    result=item["result"],
                    reason="Learned from previous feedback.",
                    actions=get_actions("scam" if "Scam" in item["result"] else "safe"),
                    score=item["score"],
                    confidence=item["confidence"],
                    user_input=user_input
                )

        vec = vectorizer.transform([user_input])
        prediction = model.predict(vec)[0]

        score, words = analyze_text(user_input)
        extra, flags = detect_patterns(user_input)

        score += extra
        words.extend(flags)
        score = min(score, 100)

        if prediction == 1 or score >= 70:
            level = "scam"
            result = "🚨 Scam Message Detected"
        elif score >= 35:
            level = "suspicious"
            result = "⚠️ Suspicious Message"
        else:
            level = "safe"
            result = "✅ Safe Message"

        confidence = min(60 + score, 100)

        reason = generate_reason(words, level)
        actions = get_actions(level)

        return render_template(
            "index.html",
            result=result,
            reason=reason,
            actions=actions,
            score=score,
            confidence=confidence,
            user_input=user_input
        )

    return render_template("index.html")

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