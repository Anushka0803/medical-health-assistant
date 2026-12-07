
import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

from modules.agentic_assistant.tools import (
    get_patient_info,
    get_patient_medicines,
    get_patient_reminders,
    get_patient_appointments
)

from modules.agentic_assistant.prompts import SYSTEM_PROMPT


load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise RuntimeError("GEMINI_API_KEY is missing from .env file.")

client = genai.Client(api_key=API_KEY)


def chat_with_agent(user_message, patient_id):

    if not isinstance(user_message, str) or not user_message.strip():
        return {
            "success": False,
            "error": "Please enter a valid message."
        }

    if not patient_id:
        return {
            "success": False,
            "error": "Patient login is required."
        }

    # Bind tools to the currently logged-in patient.
    def patient_info():
        return get_patient_info(patient_id)

    def patient_medicines():
        return get_patient_medicines(patient_id)

    def patient_reminders():
        return get_patient_reminders(patient_id)

    def patient_appointments():
        return get_patient_appointments(patient_id)

    try:
        chat = client.chats.create(
            model="gemini-3.5-flash-lite",
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
                tools=[
                    patient_info,
                    patient_medicines,
                    patient_reminders,
                    patient_appointments
                ],
                temperature=0.2,
                automatic_function_calling=types.AutomaticFunctionCallingConfig(
                    maximum_remote_calls=5
                )
            )
        )

        response = chat.send_message(user_message)

        return {
            "success": True,
            "response": response.text or "I couldn't generate a response."
        }

    except Exception as error:
        print("Gemini Error:", error)

        return {
            "success": False,
            "error": "AI service is temporarily unavailable. Please try again."
        }
