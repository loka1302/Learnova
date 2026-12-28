from datetime import datetime
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field

Level = Literal["Beginner", "Intermediate", "Advanced"]
Format = Literal["Short Notes", "Detailed Notes", "Examination-Oriented Notes", "Important Points", "Definitions and Examples"]
Difficulty = Literal["Easy", "Medium", "Hard"]
Label = str

class Input(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

class ChatInput(Input):
    message: str = Field(min_length=1, max_length=8000)
    conversation_id: int | None = None
    level: Level = "Beginner"

class ConversationInput(Input):
    title: str = Field(default="New conversation", min_length=1, max_length=160)

class TopicInput(Input):
    subject: str = Field(min_length=1, max_length=160)
    topic: str = Field(min_length=1, max_length=160)
    level: Level = "Beginner"

class ConceptInput(TopicInput):
    comparison: str = Field(default="", max_length=160)
    follow_up: str = Field(default="", max_length=2000)

class NoteInput(TopicInput):
    format: Format = "Short Notes"

class SaveNote(Input):
    subject: str = Field(min_length=1, max_length=160)
    topic: str = Field(min_length=1, max_length=160)
    format: Format
    content: str = Field(min_length=1, max_length=100000)

class QuizInput(Input):
    subject: str = Field(min_length=1, max_length=160)
    topic: str = Field(min_length=1, max_length=160)
    count: Literal[5, 10, 15] = 5
    difficulty: Difficulty = "Medium"

class Question(BaseModel):
    question: str = Field(min_length=1)
    options: list[str] = Field(min_length=4, max_length=4)
    correct: int = Field(ge=0, le=3)
    explanation: str = Field(min_length=1)

class QuizOutput(BaseModel):
    questions: list[Question]

class Submit(Input):
    quiz_id: str
    answers: list[int | None]

class Profile(Input):
    name: str = Field(min_length=1, max_length=100)
    email: str = Field(default="", max_length=254)
