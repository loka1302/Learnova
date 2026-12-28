from sqlalchemy import create_engine, event
from sqlalchemy.orm import DeclarativeBase, sessionmaker
from app.core.config import DATABASE_URL

class Base(DeclarativeBase):
    pass

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {})

@event.listens_for(engine, "connect")
def enable_foreign_keys(connection, _):
    if DATABASE_URL.startswith("sqlite"):
        connection.execute("PRAGMA foreign_keys=ON")

Session = sessionmaker(bind=engine, expire_on_commit=False)

def get_db():
    with Session() as db:
        yield db
