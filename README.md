# EduVoice — Your Smart Campus Assistant

EduVoice is a student assistant built with FastAPI, SQLite, Gemini, and a responsive browser-based voice interface.

## Current capabilities
- Ask general learning and academic questions using the Gemini model.
- Ask questions about the college records currently saved in SQLite.
- Use microphone input and spoken answers in supported browsers.
- View timetable, exams, assignments, subjects/faculty, and notices.
- Add, edit, archive, and restore notices.
- View API health and interactive API docs at `/docs`.
- Use deterministic database answers for supported college queries when Gemini is unavailable.

## Run on Windows
1. Keep your private `backend/.env` file in place and make sure it contains a valid `GEMINI_API_KEY` and a supported `GEMINI_MODEL`.
2. Double-click `START_PROJECT.bat`.
3. Keep the terminal window open. The frontend opens automatically.
4. The backend API is available at `http://127.0.0.1:8000`; API docs are at `http://127.0.0.1:8000/docs`.

The startup script creates the Python virtual environment and installs dependencies only if needed. If you already have a working `.venv`, it reuses it.

## Data accuracy
The included SQLite database contains sample records. The app can answer personal college questions only when the relevant information is present in the connected database. Replace sample records with verified college data before relying on them. General academic explanations require a working Gemini API connection. No AI assistant can guarantee a correct answer to literally every possible question.

## Security
- Keep `backend/.env` private. Never upload it or commit it to GitHub.
- Never share your Gemini API key in screenshots or chats.
- The database may contain personal or institution-specific information; review it before publishing.
- Configure restricted CORS origins and appropriate authentication before public deployment.

## Main endpoints
- `GET /health`
- `GET /dashboard`
- `GET /data`
- `POST /ask`
- `GET /notices`
- `POST /add-notice`
- `PUT /update-notice/{title}`
- `POST /notices/{notice_id}/archive`
- `POST /notices/{notice_id}/restore`
