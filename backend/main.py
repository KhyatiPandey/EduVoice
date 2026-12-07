import os
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from database import (
    add_notice,
    get_college_data,
    initialize_database,
    list_notices,
    set_notice_archived,
    update_notice,
)
from chain import ask_with_chain

load_dotenv(Path(__file__).resolve().parent / ".env")
initialize_database()

app = FastAPI(
    title="EduVoice — Your Smart Campus Assistant",
    description="AI-powered learning assistant with voice support and verified campus information.",
    version="1.0.0",
)

origins = os.getenv("CORS_ORIGINS", "*").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in origins],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


class Question(BaseModel):
    question: str = Field(min_length=1, max_length=2000)


class Notice(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    details: str = Field(min_length=1, max_length=5000)
    date: str = Field(min_length=1, max_length=40)


class NoticeUpdate(BaseModel):
    details: str = Field(min_length=1, max_length=5000)
    date: str = Field(min_length=1, max_length=40)


@app.get("/")
def home():
    return {"message": "EduVoice is running!", "docs": "/docs"}


@app.get("/health")
def health():
    # A real database read catches missing/corrupt DB files instead of reporting a false green.
    try:
        data = get_college_data()
        return {"status": "ok", "database": "connected", "ai_provider": "Gemini with local fallback"}
    except Exception as exc:
        print(f"Health check failed: {type(exc).__name__}: {exc}")
        raise HTTPException(status_code=503, detail="Database is unavailable.") from exc


@app.get("/dashboard")
def dashboard():
    data = get_college_data()
    return {
        "counts": {
            "timetable": len(data["timetable"]),
            "exams": len(data["exams"]),
            "assignments": len(data["assignments"]),
            "subjects": len(data["subjects"]),
            "active_notices": len(data["notices"]),
        },
        "recent_notices": data["notices"][:3],
    }


@app.get("/data")
def college_information():
    return get_college_data()


@app.post("/ask")
def ask(request: Question):
    try:
        answer = ask_with_chain(request.question)
        return {"question": request.question, "answer": answer}
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:
        # Do not expose provider internals or API credentials to the client.
        print(f"AI request failed: {type(exc).__name__}: {exc}")
        raise HTTPException(
            status_code=502,
            detail="The AI service could not answer right now. Check your Gemini API key, model name, quota, and internet connection.",
        ) from exc


@app.get("/notices")
def get_notices(include_archived: bool = False):
    return {"notices": list_notices(include_archived=include_archived)}


@app.post("/add-notice", status_code=201)
def create_notice(notice: Notice):
    try:
        notice_id = add_notice(notice.title.strip(), notice.details.strip(), notice.date.strip())
        return {"message": "Notice added successfully!", "id": notice_id}
    except Exception as exc:
        if "UNIQUE constraint failed" in str(exc):
            raise HTTPException(status_code=409, detail="A notice with this title already exists.") from exc
        raise


@app.put("/update-notice/{title}")
def edit_notice(title: str, notice: NoticeUpdate):
    changed = update_notice(title, notice.details.strip(), notice.date.strip())
    if not changed:
        raise HTTPException(status_code=404, detail="Notice with this title was not found.")
    return {"message": "Notice updated successfully!", "title": title}


@app.post("/notices/{notice_id}/archive")
def archive_notice(notice_id: int):
    if not set_notice_archived(notice_id, True):
        raise HTTPException(status_code=404, detail="Notice was not found.")
    return {"message": "Notice archived. It is saved and can be restored later.", "id": notice_id}


@app.post("/notices/{notice_id}/restore")
def restore_notice(notice_id: int):
    if not set_notice_archived(notice_id, False):
        raise HTTPException(status_code=404, detail="Notice was not found.")
    return {"message": "Notice restored successfully!", "id": notice_id}
