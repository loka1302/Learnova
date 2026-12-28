# Student Study Assistant

A local study workspace for academic conversations, concept explanations, notes and practice quizzes. The browser displays the interface, Python runs the application, SQLite keeps your work, and Ollama runs Qwen on your computer.

## What you need

Windows 10 or 11, Python 3.11 or newer, Node.js 20.19 or newer, and Ollama. Install these programs before starting. The first setup needs internet access to download packages and the model. After setup, the app can run locally without a paid AI service.

## Step 1 — Set up the local AI

Install Ollama from its official Windows installer and open it. In PowerShell, run

```powershell
ollama pull qwen2.5:3b
ollama run qwen2.5:3b
```

The first command downloads the model. The second lets you try it directly. Type `/bye` to leave the chat. Keep Ollama running while using the app. Model speed depends on your computer.

## Step 2 — Prepare the backend

Open PowerShell in the project folder and run

```powershell
Set-Location backend
python -m venv .venv
& .\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
& .\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

The virtual environment keeps this project's Python packages together. Uvicorn starts the application server. Leave this window open. The database is created automatically as `backend/study.db` unless you change the database setting.

## Step 3 — Open the browser interface

Open a second PowerShell window in the project folder and run

```powershell
Set-Location frontend
npm.cmd install
npm.cmd run dev
```

Open http://localhost:5173 in your browser. The frontend is the screen you use. It sends your requests to the backend running in the first window.

## Step 4 — Study

1. Open Settings to set your name and check the local AI connection.
2. Use AI Chat to ask a question. Choose a level and ask follow-up questions in the same conversation.
3. Use Concept Explainer for a topic, comparison or additional question.
4. Use Notes Generator to choose a format, generate notes and save them. Find them in Saved Notes.
5. Use Quiz Generator to choose a topic, length and difficulty. Submit answers to see the score and explanations.
6. Open the dashboard for counts and recent activity. Use Chat History and Quiz History to revisit earlier work.

AI can make mistakes. Check important answers against your course materials.

## Project layout

- `frontend/` contains the React and TypeScript browser interface.
- `backend/app/routes/` contains the URLs the browser calls.
- `backend/app/services/` contains the study workflows and AI connection.
- `backend/app/database/` defines and opens the SQLite database.
- `backend/app/prompts/` contains separate instructions for each AI feature.
- `backend/app/schemas/` describes the information accepted by the backend.
- `backend/tests/` contains automated checks.

## Tests and builds

From the project folder, run the backend tests with

```powershell
Set-Location backend
& .\.venv\Scripts\python.exe -m pytest
```

The automated workflow tests use a simulated AI response so they can run without a model. For a real model check, ask about a process in operating systems, request an example in a follow-up, generate notes on normalization, and generate a five-question algebra quiz. Check factual accuracy and answer explanations yourself.

To check the frontend, open a terminal in `frontend` and run `npm.cmd run build`. The generated files appear in `frontend/dist`.

## Run the full app with Docker

From the project folder, build and start the app:

```powershell
docker build -t student-study-assistant .
docker run --rm -p 8000:8000 -v study-data:/data student-study-assistant
```

Open http://localhost:8000 to use the web interface. API documentation is at http://localhost:8000/docs. The named volume keeps the SQLite database between container runs. The container uses Docker Desktop's `host.docker.internal` address to connect to Ollama on your computer. Override `OLLAMA_URL` or `OLLAMA_MODEL` with `-e` if your setup differs. Ollama and the model are installed separately as described in Step 1.

To share the image as a file, run `docker save -o student-study-assistant.tar student-study-assistant`. On the other computer, run `docker load -i student-study-assistant.tar`, then use the `docker run` command above.

## Troubleshooting

- **Local AI unavailable** — open Ollama and check Settings again.
- **Model missing** — run `ollama pull qwen2.5:3b`.
- **Cannot reach the app** — check that the backend terminal is still running on port 8000.
- **Slow responses** — local generation depends on available memory and processing power.
- **Storage error** — check that the backend folder is writable and has free disk space. Back up `backend/study.db` when the backend is stopped.
- **Different model or database** — edit `backend/.env` and restart the backend. The example file lists the settings.

Stop the frontend and backend with Ctrl+C in their terminal windows. Your saved work remains in the database.
