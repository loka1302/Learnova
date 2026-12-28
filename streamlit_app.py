import json
import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

import httpx
import streamlit as st

st.set_page_config(page_title="Learnova", page_icon="🎓", layout="wide")
MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")
GROQ_KEY = os.getenv("GROQ_API_KEY", "")
DB = Path(os.getenv("LEARNOVA_DB", str(Path(__file__).parent / "learnova_streamlit.db")))


def connect():
    db = sqlite3.connect(DB)
    db.row_factory = sqlite3.Row
    db.executescript("""
        CREATE TABLE IF NOT EXISTS chats (id INTEGER PRIMARY KEY, title TEXT, messages TEXT, created TEXT);
        CREATE TABLE IF NOT EXISTS notes (id INTEGER PRIMARY KEY, title TEXT, content TEXT, created TEXT);
        CREATE TABLE IF NOT EXISTS attempts (id INTEGER PRIMARY KEY, title TEXT, score REAL, data TEXT, created TEXT);
        CREATE TABLE IF NOT EXISTS profile (id INTEGER PRIMARY KEY, name TEXT);
        INSERT OR IGNORE INTO profile VALUES (1, 'Student');
    """)
    return db


def rows(sql, params=()):
    with connect() as db:
        return [dict(row) for row in db.execute(sql, params).fetchall()]


def execute(sql, params=()):
    with connect() as db:
        return db.execute(sql, params).lastrowid


def timestamp():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def ai(instruction, messages, structured=False):
    if not GROQ_KEY:
        raise ValueError("Set GROQ_API_KEY to use Learnova AI.")
    payload = {"model": MODEL, "messages": [{"role": "system", "content": instruction}] + messages}
    if structured:
        payload["response_format"] = {"type": "json_object"}
    try:
        response = httpx.post("https://api.groq.com/openai/v1/chat/completions",
            headers={"Authorization": f"Bearer {GROQ_KEY}"}, json=payload, timeout=90)
        if response.status_code == 429:
            raise ValueError("Groq usage limit reached. Please try again later.")
        response.raise_for_status()
        content = response.json()["choices"][0]["message"]["content"].strip()
        if not content:
            raise ValueError("The AI returned an empty answer. Please retry.")
        return content
    except (httpx.HTTPError, KeyError, IndexError, TypeError) as exc:
        raise ValueError("Groq is unavailable. Check the configured API key and retry.") from exc


def ask(instruction, question):
    return ai(instruction, [{"role": "user", "content": question}])


def show_error(exc):
    st.error(str(exc))


def validate_quiz(raw, count):
    data = json.loads(raw)["questions"]
    if not isinstance(data, list) or len(data) != count:
        raise ValueError("The AI returned the wrong number of questions.")
    for q in data:
        if (not isinstance(q.get("question"), str) or not q["question"].strip()
            or not isinstance(q.get("options"), list) or len(q["options"]) != 4
            or not all(isinstance(o, str) and o.strip() for o in q["options"])
            or len(set(q["options"])) != 4
            or type(q.get("correct")) is not int or q["correct"] not in range(4)
            or not isinstance(q.get("explanation"), str) or not q["explanation"].strip()):
            raise ValueError("The AI returned an invalid question.")
    return data


name = rows("SELECT name FROM profile WHERE id=1")[0]["name"]
st.sidebar.title("🎓 Learnova")
st.sidebar.caption("Student workspace")
page = st.sidebar.radio("Navigation", ["Dashboard", "AI Chat", "Concept Explainer",
    "Notes Generator", "Quiz Generator", "Chat History", "Saved Notes", "Quiz History", "Settings"])
st.sidebar.caption("AI · Groq")

if page == "Dashboard":
    st.title(f"Welcome back, {name}")
    st.write("Your personal study workspace.")
    chats = rows("SELECT * FROM chats ORDER BY id DESC")
    notes = rows("SELECT * FROM notes ORDER BY id DESC")
    attempts = rows("SELECT * FROM attempts ORDER BY id DESC")
    a, b, c, d = st.columns(4)
    a.metric("Chats", len(chats))
    b.metric("Saved notes", len(notes))
    c.metric("Quizzes", len(attempts))
    d.metric("Average score", f"{sum(x['score'] for x in attempts)/len(attempts):.1f}%" if attempts else "—")
    st.subheader("Recent activity")
    activity = [(x["created"], kind, x["title"]) for kind, items in
                [("Chat", chats), ("Note", notes), ("Quiz", attempts)] for x in items]
    if not activity:
        st.info("Your study activity will appear here.")
    for date, kind, title in sorted(activity, reverse=True)[:10]:
        st.write(f"{kind} · {title}")
        st.caption(date)

elif page in ("AI Chat", "Chat History"):
    st.title(page)
    saved = rows("SELECT id, title FROM chats ORDER BY id DESC")
    ids = [x["id"] for x in saved]
    titles = {x["id"]: x["title"] for x in saved}
    selected = st.selectbox("Conversation", [None] + ids,
        format_func=lambda x: "New conversation" if x is None else titles[x])
    if page == "Chat History":
        if selected and st.button("Delete conversation"):
            execute("DELETE FROM chats WHERE id=?", (selected,))
            st.rerun()
    level = st.selectbox("Explanation level", ["Beginner", "Intermediate", "Advanced"])
    record = rows("SELECT messages FROM chats WHERE id=?", (selected,)) if selected else []
    messages = json.loads(record[0]["messages"]) if record else []
    for m in messages:
        with st.chat_message(m["role"]):
            st.markdown(m["content"])
    if not messages:
        st.info("Ask a question to begin learning.")
        for i, suggestion in enumerate(["Explain photosynthesis simply", "Summarize Newton's laws",
            "Teach me quadratic equations with an example"]):
            if st.button(suggestion, key=f"starter{i}"):
                st.session_state["suggestion"] = suggestion
    typed = st.chat_input("Ask Learnova a study question")
    question = typed or st.session_state.pop("suggestion", None)
    if question:
        with st.chat_message("user"):
            st.markdown(question)
        try:
            with st.spinner("Learnova is thinking…"):
                updated = messages + [{"role": "user", "content": question}]
                answer = ai(f"Be a clear academic tutor. Level: {level}. Use examples and acknowledge uncertainty.", updated[-20:])
                updated.append({"role": "assistant", "content": answer})
                if selected:
                    execute("UPDATE chats SET messages=? WHERE id=?", (json.dumps(updated), selected))
                else:
                    execute("INSERT INTO chats(title,messages,created) VALUES(?,?,?)",
                            (question[:100], json.dumps(updated), timestamp()))
            st.rerun()
        except ValueError as exc:
            show_error(exc)

elif page == "Concept Explainer":
    st.title(page)
    with st.form("concept"):
        subject = st.text_input("Subject")
        topic = st.text_input("Topic")
        compare = st.text_input("Compare with (optional)")
        level = st.selectbox("Level", ["Beginner", "Intermediate", "Advanced"])
        go = st.form_submit_button("Explain concept")
    if go:
        if not subject.strip() or not topic.strip():
            st.warning("Enter a subject and topic.")
        else:
            try:
                with st.spinner("Preparing explanation…"):
                    st.session_state["concept_result"] = ask(
                        f"Explain academic concepts at {level} level with steps, examples and a summary.",
                        f"Subject: {subject}\nTopic: {topic}\nCompare with: {compare}")
            except ValueError as exc:
                show_error(exc)
    if st.session_state.get("concept_result"):
        st.markdown(st.session_state["concept_result"])

elif page == "Notes Generator":
    st.title(page)
    with st.form("notes"):
        subject = st.text_input("Subject")
        topic = st.text_input("Topic")
        fmt = st.selectbox("Format", ["Short Notes", "Detailed Notes", "Examination-Oriented Notes",
                                      "Important Points", "Definitions and Examples"])
        level = st.selectbox("Level", ["Beginner", "Intermediate", "Advanced"])
        go = st.form_submit_button("Generate notes")
    if go and subject.strip() and topic.strip():
        try:
            with st.spinner("Writing notes…"):
                content = ask(f"Write {fmt} at {level} level in Markdown.", f"{subject}: {topic}")
                st.session_state["note_result"] = (topic, content)
        except ValueError as exc:
            show_error(exc)
    elif go:
        st.warning("Enter a subject and topic.")
    if st.session_state.get("note_result"):
        title, content = st.session_state["note_result"]
        st.markdown(content)
        if st.button("Save notes"):
            execute("INSERT INTO notes(title,content,created) VALUES(?,?,?)", (title, content, timestamp()))
            st.success("Notes saved.")

elif page == "Saved Notes":
    st.title(page)
    for n in rows("SELECT * FROM notes ORDER BY id DESC"):
        with st.expander(n["title"]):
            st.markdown(n["content"])
            if st.button("Delete note", key=f"del{n['id']}"):
                execute("DELETE FROM notes WHERE id=?", (n["id"],))
                st.rerun()

elif page == "Quiz Generator":
    st.title(page)
    with st.form("quiz"):
        subject = st.text_input("Subject")
        topic = st.text_input("Topic")
        count = st.selectbox("Questions", [5, 10, 15])
        difficulty = st.selectbox("Difficulty", ["Easy", "Medium", "Hard"])
        go = st.form_submit_button("Generate quiz")
    if go and subject.strip() and topic.strip():
        try:
            with st.spinner("Generating questions…"):
                prompt = ('Return JSON with a questions array. Each item has question (string), '
                          'options (four distinct strings), correct (zero-based integer), explanation (string).')
                raw = ai(prompt, [{"role": "user", "content": f"{count} {difficulty} questions on {subject}: {topic}"}], True)
                questions = validate_quiz(raw, count)
                st.session_state["quiz"] = (topic, questions)
                st.session_state["quiz_version"] = st.session_state.get("quiz_version", 0) + 1
        except (ValueError, KeyError, TypeError, AttributeError) as exc:
            show_error(exc)
    elif go:
        st.warning("Enter a subject and topic.")
    if st.session_state.get("quiz"):
        title, questions = st.session_state["quiz"]
        with st.form("answers"):
            answers = []
            for i, q in enumerate(questions):
                answers.append(st.radio(q["question"], list(range(4)), index=None,
                    format_func=lambda x, q=q: q["options"][x],
                    key=f"answer{st.session_state['quiz_version']}_{i}"))
            submit = st.form_submit_button("Submit quiz")
        if submit:
            correct = sum(a == q["correct"] for a, q in zip(answers, questions))
            score = round(correct / len(questions) * 100, 2)
            data = json.dumps({"questions": questions, "answers": answers})
            execute("INSERT INTO attempts(title,score,data,created) VALUES(?,?,?,?)",
                    (title, score, data, timestamp()))
            st.session_state["result"] = (score, json.loads(data))
            del st.session_state["quiz"]
            st.rerun()
    if st.session_state.get("result"):
        score, data = st.session_state["result"]
        st.success(f"Score: {score}%")
        for q in data["questions"]:
            st.write(q["question"])
            st.caption(f"Answer: {q['options'][q['correct']]} — {q['explanation']}")

elif page == "Quiz History":
    st.title(page)
    for attempt in rows("SELECT * FROM attempts ORDER BY id DESC"):
        with st.expander(f"{attempt['title']} · {attempt['score']}%"):
            data = json.loads(attempt["data"])
            for q, a in zip(data["questions"], data["answers"]):
                st.write(q["question"])
                st.write("Your answer:", q["options"][a] if a is not None else "Unanswered")
                st.write("Correct answer:", q["options"][q["correct"]])
                st.caption(q["explanation"])

elif page == "Settings":
    st.title(page)
    with st.form("profile"):
        new_name = st.text_input("Student name", value=name)
        save = st.form_submit_button("Save profile")
    if save and new_name.strip():
        execute("UPDATE profile SET name=? WHERE id=1", (new_name.strip(),))
        st.success("Profile saved.")
    st.write("Model:", MODEL)
    if st.button("Check AI connection"):
        if GROQ_KEY:
            st.success("Groq API key is configured. Try a chat to verify the connection.")
        else:
            st.warning("Set GROQ_API_KEY to connect to Groq.")

st.sidebar.caption("AI can make mistakes. Check important answers with your course materials.")
