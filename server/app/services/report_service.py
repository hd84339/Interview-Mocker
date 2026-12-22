import re
from typing import Optional, Dict, Any, List
from sqlalchemy.orm import Session
from app.models.report import Report
from app.models.interview import Interview
from app.models.resume import Resume
from app.services.ai_service import ai_service


class ReportService:
    def _build_paired_qa(self, interview: Interview) -> List[Dict[str, Any]]:
        questions = list(interview.questions or [])
        responses = list(interview.responses or [])

        resp_by_qid = {}
        for r in responses:
            if isinstance(r, dict) and r.get("question_id") is not None:
                resp_by_qid[str(r.get("question_id"))] = r

        paired = []
        for idx, q in enumerate(questions):
            if not isinstance(q, dict):
                continue
            qid = q.get("id", idx + 1)
            matched_resp = resp_by_qid.get(str(qid))
            if matched_resp is None and idx < len(responses) and isinstance(responses[idx], dict):
                matched_resp = responses[idx]

            # Skip trailing unanswered question if candidate finished early before answering it
            if matched_resp is None and idx > 0:
                continue

            paired.append({
                "id": qid,
                "type": q.get("type", "technical"),
                "category": q.get("category") or q.get("skill_focus") or "Technical",
                "question": q.get("question") or q.get("text") or "",
                "evaluation_criteria": q.get("evaluation_criteria", ""),
                "answer": (matched_resp or {}).get("answer", ""),
                "is_code": bool((matched_resp or {}).get("is_code", False)),
            })
        return paired

    def _extract_skills(self, db: Session, interview: Interview) -> List[str]:
        skills = []
        if interview.job_description and "Key Candidate Skills:" in interview.job_description:
            m = re.search(r"Key Candidate Skills:\s*([^.\n]+)", interview.job_description)
            if m:
                skills = [s.strip() for s in m.group(1).split(",") if s.strip()]
        if not skills and interview.resume_id:
            res_obj = db.query(Resume).filter(Resume.id == interview.resume_id).first()
            if res_obj and res_obj.parsed_skills:
                skills = list(res_obj.parsed_skills)
        return skills

    def serialize_report(self, report: Report, interview: Optional[Interview] = None) -> Dict[str, Any]:
        overall = round(float(report.overall_score or 0), 1)
        tech = round(float(report.technical_accuracy or 0), 1)
        comm = round(float(report.communication_score or 0), 1)
        q_feedback = list(report.questions_feedback or [])

        # Derive structural clarity and hire recommendation cleanly
        struct_clarity = round((tech * 0.45 + comm * 0.55), 1) if (tech or comm) else 0.0
        eye_confidence = 86.0 if (interview and interview.status == "completed") else 0.0

        if not q_feedback or overall == 0:
            hire_rec = "Incomplete"
        elif overall >= 82:
            hire_rec = "Strong Hire"
        elif overall >= 68:
            hire_rec = "Hire"
        elif overall >= 50:
            hire_rec = "Lean Hire"
        else:
            hire_rec = "Needs Improvement"

        status_label = "Completed"
        if interview:
            if interview.status == "aborted":
                status_label = "Aborted"
            elif not q_feedback and interview.status != "completed":
                status_label = "Aborted"

        return {
            "id": report.id,
            "interview_id": report.interview_id,
            "user_id": report.user_id,
            "role": interview.role_title if interview else "Software Engineer",
            "level": interview.experience_level if interview else "Mid-Level",
            "status": status_label,
            "hire_recommendation": hire_rec,
            "overall_score": overall,
            "technical_accuracy": tech,
            "communication_score": comm,
            "scores": {
                "technical_accuracy": tech,
                "structural_clarity": struct_clarity,
                "communication_delivery": comm,
                "eye_contact_confidence": eye_confidence,
            },
            "strengths": report.strengths or [],
            "improvements": report.improvements or [],
            "detailed_feedback": report.detailed_feedback or "",
            "questions_feedback": q_feedback,
            "created_at": report.created_at.isoformat() if report.created_at else None,
        }

    async def generate_report_for_interview(
        self,
        db: Session,
        user_id: int,
        interview_id: int,
        eye_contact_score: Optional[float] = None,
    ) -> Dict[str, Any]:
        interview = db.query(Interview).filter(Interview.id == interview_id).first()
        if not interview:
            raise ValueError("Interview session not found.")

        paired_qa = self._build_paired_qa(interview)
        candidate_skills = self._extract_skills(db, interview)

        ai_report = await ai_service.generate_feedback_report(
            role_title=interview.role_title,
            questions_and_responses=str(paired_qa),
            paired_qa=paired_qa,
            eye_contact_score=eye_contact_score,
            candidate_skills=candidate_skills,
        )

        if interview.status != "completed":
            interview.status = "completed"

        existing_report = db.query(Report).filter(
            Report.interview_id == interview.id,
            Report.user_id == user_id
        ).first()

        if existing_report:
            existing_report.overall_score = ai_report.get("overall_score", 0.0)
            existing_report.technical_accuracy = ai_report.get("technical_accuracy", 0.0)
            existing_report.communication_score = ai_report.get("communication_score", 0.0)
            existing_report.strengths = ai_report.get("strengths", [])
            existing_report.improvements = ai_report.get("improvements", [])
            existing_report.detailed_feedback = ai_report.get("detailed_feedback", "")
            existing_report.questions_feedback = ai_report.get("questions_feedback", [])
            db.commit()
            db.refresh(existing_report)
            report = existing_report
        else:
            report = Report(
                interview_id=interview.id,
                user_id=user_id,
                overall_score=ai_report.get("overall_score", 0.0),
                technical_accuracy=ai_report.get("technical_accuracy", 0.0),
                communication_score=ai_report.get("communication_score", 0.0),
                strengths=ai_report.get("strengths", []),
                improvements=ai_report.get("improvements", []),
                detailed_feedback=ai_report.get("detailed_feedback", ""),
                questions_feedback=ai_report.get("questions_feedback", [])
            )
            db.add(report)
            db.commit()
            db.refresh(report)

        serialized = self.serialize_report(report, interview)
        if eye_contact_score is not None:
            serialized["scores"]["eye_contact_confidence"] = round(float(eye_contact_score), 1)
        if ai_report.get("structural_clarity") is not None:
            serialized["scores"]["structural_clarity"] = round(float(ai_report["structural_clarity"]), 1)
        if ai_report.get("hire_recommendation"):
            serialized["hire_recommendation"] = ai_report["hire_recommendation"]
        return serialized


report_service = ReportService()
