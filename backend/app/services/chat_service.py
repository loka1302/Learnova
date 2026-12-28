from app.services.ai_service import prompt

def chat_prompt(level: str) -> str:
    return prompt("chat", level)

def context_messages(messages, question: str):
    return [{"role": m.role, "content": m.content} for m in messages[-20:]] + [{"role": "user", "content": question}]
