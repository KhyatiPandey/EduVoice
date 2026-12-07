import json
import os
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv
from langchain_core.prompts import ChatPromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI

from database import get_college_data
from offline_assistant import answer_from_database

load_dotenv(Path(__file__).resolve().parent / ".env")

SYSTEM_PROMPT = """You are EduVoice, a helpful AI learning and campus assistant.
Help students with general academic and learning questions, including programming,
mathematics, science, study techniques, and explanations. Give clear, beginner-friendly
answers and examples when useful.

For questions about this specific college or the student's personal records, use ONLY
the supplied college database. Never invent class times, exam dates, deadlines, faculty,
attendance, fees, results, or notices. If the required college-specific fact is absent,
say: I don't have that information in the connected college records.

For active notice questions, use only active notices supplied in the database.
If a question combines general learning with college-specific information, answer the
general part and clearly identify any missing college-specific details.
Do not claim to have accessed live college portals, student accounts, or the internet.
Keep answers accurate, friendly, and suitable for being read aloud.

COLLEGE DATABASE:
{college_data}

Student question: {question}
"""


@lru_cache(maxsize=1)
def _get_chain():
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is missing. Add it to backend/.env.")
    model_name = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    llm = ChatGoogleGenerativeAI(
        model=model_name,
        google_api_key=api_key,
        temperature=0.2,
    )
    prompt = ChatPromptTemplate.from_template(SYSTEM_PROMPT)
    return prompt | llm


def _response_to_text(content):
    if isinstance(content, str):
        return content.strip()
    if isinstance(content, list):
        parts = []
        for item in content:
            if isinstance(item, str):
                parts.append(item)
            elif isinstance(item, dict) and item.get("text"):
                parts.append(item["text"])
        return "\n".join(parts).strip()
    return str(content).strip()


def ask_with_chain(question: str) -> str:
    # Prefer verified database answers for supported college queries. This prevents
    # Gemini from incorrectly saying it has no information when records are present.
    offline_answer = answer_from_database(question)
    if offline_answer is not None:
        return offline_answer

    data = get_college_data()
    try:
        response = _get_chain().invoke({
            "college_data": json.dumps(data, ensure_ascii=False, indent=2),
            "question": question.strip(),
        })
        answer = _response_to_text(response.content)
        return answer or "Sorry, I could not generate an answer. Please try again."
    except Exception:
        # General questions still depend on Gemini; don't invent an answer offline.
        raise
