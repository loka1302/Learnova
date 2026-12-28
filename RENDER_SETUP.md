# Deploy Learnova on Render

Learnova can serve its browser interface and Python backend together as one Render web service.

## Before you begin

Create a Groq account and obtain an API key from the Groq Console. Groq's free plan has usage limits. AI requests are sent to Groq. Avoid entering sensitive personal information.

## Render setup

Push the updated project to GitHub. In Render, create a Web Service from the Learnova repository. Use the repository root as the root directory and Python as the runtime.

Build command

```sh
npm ci --prefix frontend && npm run build --prefix frontend && python -c "import shutil; shutil.copytree('frontend/dist', 'backend/frontend-dist', dirs_exist_ok=True)" && pip install -r backend/requirements.txt
```

Start command

```sh
cd backend && uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

Set the environment variables in Render

- `GROQ_MODEL` = `openai/gpt-oss-20b`
- `GROQ_API_KEY` = your Groq API key

The included `render.yaml` also describes this service for Render Blueprint deployment. Supply the API key when prompted.

Open the service URL after deployment. The Settings screen shows whether a key is configured. Try a chat to confirm the model actually responds.

## Storage

The default SQLite database is stored in the service filesystem. On an ephemeral Render filesystem, saved work can disappear on redeployment or restart. Persistent storage requires a suitable persistent disk or a database service, which may incur costs. This version uses one shared student profile, so avoid storing private student information on a public demo.

## Local development

Set `GROQ_API_KEY` and optionally `GROQ_MODEL` in `backend/.env`. Restart the backend after changes.
