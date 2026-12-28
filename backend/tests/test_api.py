import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database.connection import Base, get_db
from app.database.models import User
from app.main import app
from app.services import ai_service

@pytest.fixture
def client(tmp_path):
    engine = create_engine(f"sqlite:///{tmp_path / 'test.db'}", connect_args={"check_same_thread":False})
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine, expire_on_commit=False)
    with factory() as db:
        db.add(User(user_id=1, name="Test"))
        db.commit()
    def override():
        with factory() as db:
            yield db
    app.dependency_overrides[get_db] = override
    # The test database is initialized above, so no application startup is needed.
    yield TestClient(app)
    app.dependency_overrides.clear()
    engine.dispose()

def test_notes_dashboard_and_missing(client):
    note = client.post("/notes", json={"subject":"Math","topic":"Algebra","format":"Short Notes","content":"A variable represents a value."})
    assert note.status_code == 201
    assert client.get("/dashboard").json()["notes"] == 1
    assert client.get("/notes").json()[0]["topic"] == "Algebra"
    assert client.delete("/notes/1").status_code == 204
    assert client.get("/conversations/999").status_code == 404
    assert client.post("/chat", json={"message":" "}).status_code == 422

def test_chat_and_quiz(client, monkeypatch):
    async def fake(system, messages, structured=False):
        if structured:
            import json
            q = {"question":"What is 1+1?", "options":["2","3","4","5"],"correct":0,"explanation":"Adding one and one gives two."}
            return json.dumps({"questions":[q]*5})
        return "A process is a running program."
    monkeypatch.setattr("app.routes.chat.generate", fake)
    monkeypatch.setattr("app.services.quiz_service.generate", fake)
    chat = client.post("/chat", json={"message":"Explain a process"}).json()
    assert len(chat["messages"]) == 2
    follow = client.post("/chat", json={"message":"Example?", "conversation_id":chat["id"]}).json()
    assert len(follow["messages"]) == 4
    quiz = client.post("/quiz/generate", json={"subject":"Math","topic":"Addition","count":5}).json()
    assert "correct" not in quiz["questions"][0]
    result = client.post("/quiz/submit", json={"quiz_id":quiz["quiz_id"],"answers":[0,0,1,None,0]}).json()
    assert result["score"] == 60
    assert client.get("/dashboard").json() == {"chats":1,"notes":0,"quizzes":1,"average":60}
    assert client.get("/quiz/history").json()[0]["score"] == 60
