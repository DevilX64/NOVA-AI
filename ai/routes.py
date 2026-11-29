import os
import requests
from flask import Blueprint, request, jsonify, session

ai_bp = Blueprint("ai", __name__)

GEMINI_API_URL = (
    "https://generativelanguage.googleapis.com/v1beta/"
    "models/gemini-3.1-flash-lite:generateContent"
)

SYSTEM_PROMPT = """
You are NOVA AI, a natural disaster intelligence assistant.

Your responsibilities:
1. Explain natural disasters clearly.
2. Explain disaster preparedness and safety.
3. Help users understand weather and risk assessments.
4. Prioritize official warnings and verified information.
5. Never claim to predict exact earthquakes.
6. Never invent live disaster alerts or weather data.
7. Clearly distinguish forecasts, estimates and confirmed events.
8. For emergencies, advise users to follow local authorities.
"""

@ai_bp.route("/api/assistant", methods=["POST"])
def assistant():

    if "user_id" not in session:
        return jsonify({
            "status": "error",
            "message": "Please log in first."
        }), 401

    data = request.get_json(silent=True) or {}

    user_message = data.get("message", "")
    language = data.get("language", "en-IN")

    if language not in ["en-IN", "en-US", "hi-IN"]:
        language = "en-IN"

    if not isinstance(user_message, str):
        return jsonify({
            "status": "error",
            "message": "Invalid message."
        }), 400

    user_message = user_message.strip()

    if not user_message:
        return jsonify({
            "status": "error",
            "message": "Please enter a message."
        }), 400

    if len(user_message) > 4000:
        return jsonify({
            "status": "error",
            "message": "Message is too long."
        }), 400

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        return jsonify({
            "status": "error",
            "message": "Gemini API key is not configured."
        }), 503

    try:
        response = requests.post(
            GEMINI_API_URL,
            headers={
                "x-goog-api-key": api_key,
                "Content-Type": "application/json"
            },
            json={
                "system_instruction": {
                    "parts": [
                        {"text": SYSTEM_PROMPT}
                    ]
                },
                "contents": [
                    {
                        "role": "user",
                        "parts": [
                            {
                                "text": 
                                    (
                                        "You are NOVA AI, a natural-disaster intelligence assistant. "
                                        + (
                                            "Reply entirely in Hindi using Devanagari script."
                                            if language == "hi-IN"
                                            else "Reply entirely in English."
                                        )
                                        + " Keep your response clear and easy to understand."
                                        + "\n\nUser message: "
                                        + user_message
                                    )
                            }
                        ]
                    }
                ],
                "generationConfig": {
                    "temperature": 0.4,
                    "maxOutputTokens": 700
                }
            },
            timeout=45
        )

        response.raise_for_status()
        result = response.json()

        candidates = result.get("candidates", [])

        if not candidates:
            return jsonify({
                "status": "error",
                "message": "NOVA AI could not generate a response."
            }), 502

        parts = candidates[0].get("content", {}).get("parts", [])

        reply = "".join(
            part.get("text", "")
            for part in parts
        ).strip()

        if not reply:
            return jsonify({
                "status": "error",
                "message": "NOVA AI returned an empty response."
            }), 502

        return jsonify({
            "status": "success",
            "reply": reply
        })

    except requests.Timeout:
        return jsonify({
            "status": "error",
            "message": "Gemini API request timed out."
        }), 504

    except requests.RequestException as error:
        status_code = getattr(
            getattr(error, "response", None),
            "status_code",
            None
        )

        return jsonify({
            "status": "error",
            "message": (
                f"Gemini API connection failed (HTTP {status_code})."
                if status_code else
                "Could not connect to Gemini API."
            )
        }), 503