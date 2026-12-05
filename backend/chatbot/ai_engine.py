import time
import os
from dotenv import load_dotenv
from google import genai
from backend.rag.retrieve import retrieve_information

# Load environment variables
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("Gemini API key not found! Check your .env file.")

# Initialize Gemini
client = genai.Client(api_key=api_key)


def get_ai_response(question):

    # 1. Retrieve relevant medical information
    results = retrieve_information(question, top_k=3)

    # 2. Check whether relevant information exists
    if not results or results[0]["score"] < 0.35:
        return (
            "I could not find sufficiently relevant information "
            "in my medical knowledge base to answer your question.\n\n"
            "Please consult a qualified healthcare professional."
        )

    # 3. Select the best-matching topic
    main_topic = results[0].get("topic", "General")

    relevant_results = [
        result for result in results
        if result.get("topic", "General") == main_topic
        and result["score"] >= 0.35
    ]

    if not relevant_results:
        relevant_results = [results[0]]

    # 4. Prepare medical context and unique sources
    medical_context = ""
    sources = []

    for number, result in enumerate(relevant_results, start=1):

        medical_context += (
            f"\nMedical Information {number}\n"
            f"Topic: {result.get('topic', 'General')}\n"
            f"Information: {result['text']}\n"
        )

        source = {
            "name": result["source"],
            "url": result["url"]
        }

        if source not in sources:
            sources.append(source)

    # 5. Prepare Gemini prompt
    prompt = f"""
You are a professional and friendly AI Health Assistant.

Your job is to provide clear, structured and easy-to-understand
health information using the supplied medical knowledge.

MEDICAL SAFETY RULES:
- Use only the supplied medical information for medical facts.
- Never invent medical facts or sources.
- Never diagnose a person's medical condition.
- Never prescribe medicines or dosages.
- If information is insufficient, clearly say so.
- Encourage users to consult qualified healthcare professionals.
- For possible emergencies, advise immediate medical help.
- Never claim to replace a doctor.

ANSWER FORMATTING RULES:
- Write in plain text, NOT Markdown or HTML.
- Start with a short, meaningful health topic title.
- Write each heading on a separate line.
- Leave one blank line between sections.
- Use the bullet symbol • for lists.
- Use short, readable paragraphs.
- Keep the answer professional and easy to understand.
- Do not use numbered headings.
- Do not use Markdown symbols such as **, ## or *.
- Do not write the entire answer in one paragraph.
- Do not repeat information.
- Do not include source names or URLs in your answer.
  The application will attach the sources separately.

SUGGESTED STRUCTURE:
Use only the sections relevant to the user's question.

OVERVIEW
Give a short explanation of the health topic.

COMMON SIGNS AND SYMPTOMS
Use bullet points when relevant information is available.

CAUSES AND RISK FACTORS
Explain the relevant causes and risk factors.

MANAGEMENT AND GENERAL CARE
Give safe general information from the supplied context.

WHEN TO SEEK MEDICAL HELP
Explain when professional or urgent care is needed,
if supported by the supplied information.

MEDICAL DISCLAIMER
Include one short educational-use disclaimer when appropriate.

For simple questions, answer directly instead of forcing
all the sections above.

MEDICAL INFORMATION:
{medical_context}

USER QUESTION:
{question}
"""

        # 6. Generate response using Gemini with automatic retry
    for attempt in range(3):
        try:
            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=prompt
            )

            answer = response.text

            if not answer:
                return (
                    "Sorry, I could not generate an answer.\n\n"
                    "Please try again."
                )

            break

        except Exception as e:
            print("GEMINI ERROR:", repr(e))

            error_message = str(e)

            if "503" in error_message or "UNAVAILABLE" in error_message:
                if attempt < 2:
                    time.sleep(2 * (attempt + 1))
                    continue

            return (
                "Sorry, the AI service is temporarily unavailable.\n\n"
                "Please try again later."
            )

    # 7. Attach source references only once
    if sources:
        answer += "\n\n--------------------------------\n"
        answer += "SOURCES\n"

        for source in sources:
            answer += f"• {source['name']}: {source['url']}\n"

    return answer
