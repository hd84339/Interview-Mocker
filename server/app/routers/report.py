from fastapi import APIRouter, Depends, HTTPException, Body
from sqlalchemy.orm import Session
from typing import Optional, Dict, Any
from app.database.connection import get_db
from app.services.report_service import report_service
from app.auth.dependencies import get_current_user
from app.models.user import User
from app.models.report import Report
from app.models.interview import Interview

router = APIRouter(prefix="/reports", tags=["Reports"])


@router.post("/generate/{interview_id}")
async def generate_report(
    interview_id: str,
    payload: Optional[Dict[str, Any]] = Body(default=None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        int_id = int(interview_id.replace("int_", ""))
    except ValueError:
        raise HTTPException(status_code=404, detail="Interview not found")

    interview = db.query(Interview).filter(
        Interview.id == int_id,
        Interview.user_id == current_user.id
    ).first()
    if not interview:
        raise HTTPException(status_code=404, detail="Interview session not found")

    eye_score = (payload or {}).get("eye_contact_score")
    try:
        return await report_service.generate_report_for_interview(
            db, user_id=current_user.id, interview_id=int_id, eye_contact_score=eye_score
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/{report_id}")
async def get_report(
    report_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        r_id = int(report_id.replace("int_", "").replace("rep_", ""))
    except ValueError:
        r_id = 0

    # 1. Try matching by interview_id first (since UI navigates to /report/<interview_id>)
    report = db.query(Report).filter(
        Report.interview_id == r_id,
        Report.user_id == current_user.id
    ).order_by(Report.created_at.desc()).first()

    # 2. Fallback to Report.id
    if not report and r_id:
        report = db.query(Report).filter(
            Report.id == r_id,
            Report.user_id == current_user.id
        ).first()

    # 3. If the interview exists without a generated report yet, generate it automatically
    if not report and r_id:
        interview = db.query(Interview).filter(
            Interview.id == r_id,
            Interview.user_id == current_user.id
        ).first()
        if interview:
            return await report_service.generate_report_for_interview(
                db, user_id=current_user.id, interview_id=interview.id
            )

    if not report:
        raise HTTPException(status_code=404, detail="Report not found")

    interview = db.query(Interview).filter(Interview.id == report.interview_id).first()
    return report_service.serialize_report(report, interview)


@router.delete("/{report_id}")
def delete_report(
    report_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        r_id = int(report_id.replace("int_", "").replace("rep_", ""))
    except ValueError:
        raise HTTPException(status_code=404, detail="Report not found")

    deleted = False
    reports = db.query(Report).filter(
        ((Report.interview_id == r_id) | (Report.id == r_id)),
        Report.user_id == current_user.id
    ).all()
    for rep in reports:
        db.delete(rep)
        deleted = True

    interview = db.query(Interview).filter(
        Interview.id == r_id,
        Interview.user_id == current_user.id
    ).first()
    if interview:
        db.delete(interview)
        deleted = True

    if not deleted:
        raise HTTPException(status_code=404, detail="Report not found")

    db.commit()
    return {"deleted": True, "id": r_id}
