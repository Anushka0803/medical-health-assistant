from flask import Blueprint, request, jsonify, render_template

from backend.chatbot.ai_engine import get_ai_response
from backend.chatbot.safety import check_safety

# Create Blueprint FIRST
chatbot_bp = Blueprint("chatbot", __name__)


# Chatbot webpage
@chatbot_bp.route("/chatbot")
def chatbot_page():
    return render_template("chatbot.html")


# Chatbot API
@chatbot_bp.route("/api/chat", methods=["POST"])
def chat():

    data = request.get_json(silent=True) or {}

    question = data.get("message", "").strip()

    if not question:
        return jsonify({
            "success": False,
            "message": "Please enter a question."
        }), 400

    if len(question) > 2000:
        return jsonify({
            "success": False,
            "message": "Question is too long."
        }), 400

    safety_message = check_safety(question)

    if safety_message:
        return jsonify({
            "success": True,
            "reply": safety_message
        })

    try:
        answer = get_ai_response(question)

        return jsonify({
            "success": True,
            "reply": answer
        })

    except Exception as e:
        print("GEMINI ERROR:", repr(e))

        return jsonify({
            "success": False,
            "message": "Unable to generate an answer. Please try again."
        }), 500