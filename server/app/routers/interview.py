from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Union, Any, Dict
from pydantic import BaseModel

from app.database.connection import get_db
from app.schemas.interview import InterviewCreate, InterviewResponse, AnswerSubmit
from app.services.interview_service import interview_service
from app.auth.dependencies import get_current_user
from app.models.user import User
from app.models.interview import Interview
from app.models.report import Report

router = APIRouter(prefix="/interviews", tags=["Interviews"])


class FlexibleInterviewCreate(BaseModel):
    role_title: str = "Software Engineer"
    role: str = ""
    job_description: str = ""
    company_name: str = "Tech Company"
    experience_level: str = "Mid-Level"
    level: str = ""
    difficulty: str = "Medium"
    type: str = "Technical"
    duration: int = 30
    resume_id: Union[int, None] = None
    resumeId: Union[int, None] = None
    skills: Union[List[str], None] = None


@router.post("", response_model=InterviewResponse)
async def create_interview(
    interview_in: FlexibleInterviewCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    actual_resume_id = interview_in.resume_id or interview_in.resumeId
    final_in = InterviewCreate(
        role_title=interview_in.role or interview_in.role_title,
        job_description=interview_in.job_description,
        company_name=interview_in.company_name,
        experience_level=interview_in.level or interview_in.experience_level,
        difficulty=interview_in.difficulty,
        duration=interview_in.duration,
        resume_id=actual_resume_id,
        skills=interview_in.skills
    )
    return await interview_service.create_interview(db, user_id=current_user.id, interview_in=final_in)


@router.get("")
def get_user_interviews(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    interviews = (
        db.query(Interview)
        .filter(Interview.user_id == current_user.id)
        .order_by(Interview.created_at.desc())
        .all()
    )
    reports = db.query(Report).filter(Report.user_id == current_user.id).all()
    score_by_interview = {r.interview_id: round(float(r.overall_score or 0), 1) for r in reports}

    enriched = []
    for iv in interviews:
        q_count = len(iv.questions or [])
        r_count = len(iv.responses or [])
        has_report = iv.id in score_by_interview
        if iv.status == "completed" or has_report:
            ui_status = "Completed"
        elif iv.status == "aborted" or (iv.status == "in_progress" and r_count == 0):
            ui_status = "Aborted"
        else:
            ui_status = "Completed" if r_count > 0 else "Aborted"

        dt = iv.created_at
        enriched.append({
            "id": iv.id,
            "user_id": iv.user_id,
            "role_title": iv.role_title,
            "role": iv.role_title,
            "experience_level": iv.experience_level,
            "level": iv.experience_level,
            "type": iv.difficulty or "Technical",
            "difficulty": iv.difficulty,
            "duration": iv.duration,
            "questions": iv.questions,
            "questions_count": q_count,
            "score": score_by_interview.get(iv.id, 0),
            "status": ui_status,
            "date": dt.strftime("%Y-%m-%d") if dt else "",
            "time": dt.strftime("%H:%M") if dt else "",
            "started_at": iv.started_at.isoformat() if iv.started_at else None,
            "created_at": dt.isoformat() if dt else None,
        })
    return enriched


@router.get("/{interview_id}")
def get_interview(
    interview_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        int_id = int(interview_id.replace("int_", ""))
    except ValueError:
        raise HTTPException(status_code=404, detail="Interview not found")

    interview = interview_service.get_interview(db, interview_id=int_id)
    if not interview or interview.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Interview not found")
    return interview

@router.post("/{interview_id}/start")
async def start_interview(
    interview_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        int_id = int(interview_id.replace("int_", ""))
    except ValueError:
        raise HTTPException(status_code=404, detail="Interview not found")
    
    interview = interview_service.get_interview(db, interview_id=int_id)
    if not interview or interview.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Interview not found")
        
    res = await interview_service.start_interview(db, int_id)
    return res


@router.post("/{interview_id}/answers")
@router.post("/{interview_id}/answer")
async def submit_answer(
    interview_id: str,
    body: Dict[str, Any],
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        int_id = int(interview_id.replace("int_", ""))
    except ValueError:
        int_id = 0

    interview = interview_service.get_interview(db, interview_id=int_id)
    if not interview or interview.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Interview not found or unauthorized")

    res = await interview_service.process_answer(db, int_id, body)
    if not res:
        raise HTTPException(status_code=400, detail="Failed to process answer")
    return res
