from app.services.ai_service import generate, prompt

async def generate_notes(data):
    instruction = f"Subject: {data.subject}\nTopic: {data.topic}\nFormat: {data.format}"
    return await generate(prompt("notes", data.level), [{"role": "user", "content": instruction}])

async def explain(data):
    instruction = f"Subject: {data.subject}\nTopic: {data.topic}"
    if data.comparison:
        instruction += f"\nCompare with: {data.comparison}"
    if data.follow_up:
        instruction += f"\nAdditional question: {data.follow_up}"
    return await generate(prompt("concept", data.level), [{"role": "user", "content": instruction}])
