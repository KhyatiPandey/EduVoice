"""Example script to add a notice without duplicating an existing title."""
from database import initialize_database, add_notice

if __name__ == "__main__":
    initialize_database()
    try:
        notice_id = add_notice(
            "Library Hours",
            "The library will remain open during regular college hours.",
            "2026-09-15",
        )
        print(f"Notice added. ID: {notice_id}")
    except Exception as exc:
        print(f"Notice was not added: {exc}")
