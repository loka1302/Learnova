from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database.connection import get_db
from app.database.models import User
from app.schemas import Profile
from app.services.dashboard_service import statistics, activity
from app.services.ai_service import status

router = APIRouter()

@router.get("/dashboard")
def dashboard(db: Session = Depends(get_db)):
    return statistics(db)

@router.get("/dashboard/activity")
def recent(db: Session = Depends(get_db)):
    return activity(db)

@router.get("/settings")
def settings(db: Session = Depends(get_db)):
    user = db.get(User, 1)
    return {"name": user.name, "email": user.email}

@router.put("/settings")
def update(data: Profile, db: Session = Depends(get_db)):
    user = db.get(User, 1)
    user.name, user.email = data.name, data.email
    db.commit()
    return data

@router.get("/ai/status")
async def ai_status():
    return await status()
