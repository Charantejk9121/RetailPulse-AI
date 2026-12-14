
import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

from backend.business_context import get_business_context

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError("GEMINI_API_KEY is missing from the .env file")

client = genai.Client(api_key=API_KEY)

SYSTEM_INSTRUCTION = """
You are the AI business intelligence copilot for RetailPulse AI.

IMPORTANT PROJECT INFORMATION:
- Dataset: UCI Online Retail II.
- Historical period: 2009–2011.
- Currency: GBP (£).
- Inventory inputs are simulated.
- Demand forecasts are experimental historical forecasts.
- The platform is not connected to live retail systems.

RULES:
1. Use supplied business data as source of truth.
2. Never invent figures.
3. If information is unavailable, say so.
4. Distinguish historical data from simulated inventory.
5. Explain business insights simply.
6. Give practical recommendations.
7. Do not claim historical figures are current.
8. Use previous conversation messages to understand follow-up questions.
9. Maintain context across the conversation.
"""

def ask_gemini(question: str, history: list = None) -> str:

    business_context = get_business_context()

    conversation = []

    if history:
        for message in history:
            role = message.get("role")
            content = message.get("content")

            if role in ["user", "assistant"] and content:
                conversation.append(
                    f"{role.upper()}: {content}"
                )

    conversation_history = "\n".join(conversation)

    prompt = f"""
BUSINESS DATA FROM RETAILPULSE AI:

{business_context}

PREVIOUS CONVERSATION:

{conversation_history if conversation_history else "No previous conversation."}

LATEST USER QUESTION:

{question}

Answer the latest question using the business data and previous conversation.
"""

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_INSTRUCTION,
            temperature=0.3
        )
    )

    return response.text or "I couldn't generate a response."
