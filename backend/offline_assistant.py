"""Reliable database-backed answers when the Gemini API is unavailable or over quota."""
import re
from database import get_college_data


def _clean(value):
    return re.sub(r"[^a-z0-9 ]+", " ", str(value).lower()).strip()


def _contains_any(question: str, terms) -> bool:
    """Match complete words/phrases, not accidental substrings (e.g. test in latest)."""
    return any(re.search(rf"\b{re.escape(term)}\b", question) for term in terms)


def answer_from_database(question: str):
    """Return a grounded answer for common college queries, or None if unsupported."""
    q = _clean(question)
    data = get_college_data()

    # Notices first: an "exam notice" is still a notice query.
    if _contains_any(q, ("notice", "notices", "announcement", "announcements", "circular", "circulars")):
        rows = data["notices"]
        matched = [r for r in rows if _clean(r["title"]) in q]
        if matched:
            return "\n".join(f'{r["title"]} ({r["date"]}): {r["details"]}' for r in matched)
        if rows:
            return "Active college notices:\n" + "\n".join(
                f'{r["title"]} ({r["date"]}): {r["details"]}' for r in rows
            )
        return "I don't have that information."

    # Timetable
    if _contains_any(q, ("timetable", "class schedule", "class time", "classes today", "lecture")):
        rows = data["timetable"]
        if not rows:
            return "I don't have that information."
        return "Your saved timetable is:\n" + "\n".join(
            f'{r["day"]}: {r["subject"]} at {r["time"]}' for r in rows
        )

    # Exams
    if _contains_any(q, ("exam", "exams", "test", "tests", "mid term", "midterm")):
        rows = data["exams"]
        matched = [r for r in rows if _clean(r["subject"]) in q]
        if matched:
            return "\n".join(f'{r["subject"]} exam: {r["date"]} at {r["time"]}.' for r in matched)
        if rows and _contains_any(q, ("when", "schedule", "date", "time", "exam")):
            return "Saved exam schedule:\n" + "\n".join(
                f'{r["subject"]}: {r["date"]} at {r["time"]}' for r in rows
            )
        return "I don't have that information."

    # Assignments
    if _contains_any(q, ("assignment", "assignments", "homework", "submission", "submissions", "deadline", "deadlines", "submit")):
        rows = data["assignments"]
        matched = [r for r in rows if _clean(r["subject"]) in q]
        if matched:
            return "\n".join(f'{r["subject"]} assignment deadline: {r["deadline"]}.' for r in matched)
        if rows:
            return "Saved assignment deadlines:\n" + "\n".join(
                f'{r["subject"]}: {r["deadline"]}' for r in rows
            )
        return "I don't have that information."

    # Subject and faculty directory
    if _contains_any(q, ("faculty", "teacher", "professor", "subject", "course", "course code")):
        rows = data["subjects"]
        matched = [r for r in rows if _clean(r["name"]) in q or _clean(r["code"]) in q]
        if matched:
            return "\n".join(
                f'{r["name"]} ({r["code"]}) — Faculty: {r["faculty"]}.' for r in matched
            )
        if rows and _contains_any(q, ("list", "all", "show")):
            return "Saved subject and faculty directory:\n" + "\n".join(
                f'{r["name"]} ({r["code"]}) — {r["faculty"]}' for r in rows
            )
        return "I don't have that information."

    # College-specific facts not represented in the current schema
    if _contains_any(q, ("attendance", "my attendance", "fee", "hostel", "result", "marks", "cgpa")):
        return "I don't have that information."

    return None
