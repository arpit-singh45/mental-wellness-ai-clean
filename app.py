# backend/app.py
from flask import Flask, request, jsonify
import os
import datetime


google_key = os.getenv("GOOGLE_API_KEY")
openai_key = os.getenv("OPENAI_KEY")


# Vertex AI client
from google import genai
from google.auth import exceptions as auth_exceptions

# Firestore
from google.cloud import firestore

app = Flask(__name__)

# Load env
PROJECT_ID = os.environ.get("GCP_PROJECT")
LOCATION = os.environ.get("GCP_LOCATION", "us-central1")
MODEL = os.environ.get("GEMINI_MODEL", "gemini-1.5-pro")

# Initialize Vertex client
try:
    client = genai.Client(project=PROJECT_ID, location=LOCATION)
except Exception as e:
    client = None

# Initialize Firestore
try:
    db = firestore.Client(project=PROJECT_ID)
except Exception:
    db = None

# Simple health check
@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "time": datetime.datetime.utcnow().isoformat()})

@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json() or {}
    user_id = data.get("user_id", "anonymous")
    message = data.get("message", "")
    mood = data.get("mood")  # optional numeric mood score

    if not message:
        return jsonify({"error": "message is required"}), 400

    # Build a system prompt with safety and role
    system_prompt = (
        "You are MindCool, an empathetic, supportive mental wellness assistant. "
        "You are NOT a substitute for a licensed professional. If the user expresses self-harm or suicidal intent, "
        "provide crisis resources and instruct them to seek immediate help. Keep responses concise (max 200 words)."
    )

    user_content = (
        f"User message: {message}\n"
        "Respond with three parts separated by '\n---\n':\n"
        "1) A supportive conversational reply (empathetic).\n"
        "2) One short CBT-style micro-exercise (<= 3 steps) the user can do in 2-5 minutes.\n"
        "3) One journaling prompt or daily micro-action the user can practice."
    )

    prompt = f"{system_prompt}\n\n{user_content}"

    # Call Vertex (Gemini)
    try:
        gen_response = client.models.generate_content(
            model=MODEL,
            contents=prompt,
        )
        text = gen_response.text
    except Exception as e:
        return jsonify({"error": "Vertex AI request failed", "details": str(e)}), 500

    # Save mood log if Firestore available
    if db is not None:
        try:
            doc_ref = db.collection("mood_logs").document()
            doc_ref.set({
                "user_id": user_id,
                "message": message,
                "response": text,
                "mood": mood,
                "timestamp": datetime.datetime.utcnow(),
            })
        except Exception:
            pass

    return jsonify({"reply": text})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8080)))
