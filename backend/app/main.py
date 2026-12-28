from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.exc import SQLAlchemyError
from app.database.connection import Base, engine, Session
from app.database.models import User
from app.routes import chat, notes, quiz, dashboard

@asynccontextmanager
async def lifespan(app):
    Base.metadata.create_all(engine)
    with Session() as db:
        if not db.get(User, 1):
            db.add(User(user_id=1, name="Student"))
            db.commit()
    yield

app = FastAPI(title="Student Study Assistant", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"], allow_methods=["GET", "POST", "PUT", "DELETE"], allow_headers=["Content-Type"])

@app.exception_handler(SQLAlchemyError)
async def storage_error(request: Request, exc: SQLAlchemyError):
    return JSONResponse(status_code=503, content={"detail": "Storage is unavailable. Check the database and retry."})

frontend_dir = Path(__file__).resolve().parent.parent / "frontend-dist"
has_frontend = (frontend_dir / "index.html").is_file()

for router in (chat.router, notes.router, quiz.router, dashboard.router):
    app.include_router(router, prefix="/api" if has_frontend else "")

if has_frontend:
    app.mount("/assets", StaticFiles(directory=frontend_dir / "assets"), name="assets")

    @app.get("/{path:path}", include_in_schema=False)
    async def frontend_page(path: str):
        return FileResponse(frontend_dir / "index.html")
