"""
Schedule API endpoints.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
import json

from ..database import get_db
from ..schemas import ScheduleRequest, ScheduleResponse
from ..models import ScheduleHistory, User
from ..services.scheduler import SchedulerService

router = APIRouter(prefix="/api/schedules", tags=["schedules"])


@router.post("/generate", response_model=dict)
async def generate_schedule(
    request: ScheduleRequest,
    db: Session = Depends(get_db)
):
    """
    Generate a new cognitive-aware schedule.
    
    Args:
        request: Schedule generation request
        db: Database session
    
    Returns:
        Generated schedule with timetable and TLX analysis
    """
    try:
        # For now, use a default user_id (in production, get from auth token)
        user_id = "default_user"
        
        # Convert weekly routine to dict
        weekly_routine_dict = request.weekly_routine.dict() if request.weekly_routine else {
            "monday": [], "tuesday": [], "wednesday": [], "thursday": [],
            "friday": [], "saturday": [], "sunday": []
        }
        
        # Generate schedule using service
        result = SchedulerService.generate_schedule(
            current_task_text=request.current_task_text,
            previous_task_text=request.previous_task_text,
            weekly_routine=weekly_routine_dict,
            user_id=user_id,
            use_gemini=request.use_gemini
        )
        
        # Save to database
        schedule_entry = ScheduleHistory(
            user_id=user_id,
            current_task_text=request.current_task_text,
            previous_task_text=request.previous_task_text,
            generated_timetable=result.get("generated_timetable", []),
            tlx_analysis=result.get("tlx_analysis", {}),
            current_task=result.get("current_task", {}),
            previous_task=result.get("previous_task", {})
        )
        
        db.add(schedule_entry)
        db.commit()
        db.refresh(schedule_entry)
        
        # Return result
        return {
            "id": schedule_entry.id,
            "user_id": schedule_entry.user_id,
            "current_task": result.get("current_task"),
            "previous_task": result.get("previous_task"),
            "tlx_analysis": result.get("tlx_analysis"),
            "generated_timetable": result.get("generated_timetable"),
            "created_at": schedule_entry.created_at.isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/", response_model=List[dict])
async def get_schedules(
    skip: int = 0,
    limit: int = 10,
    db: Session = Depends(get_db)
):
    """
    Get schedule history for user.
    
    Args:
        skip: Number of records to skip
        limit: Maximum number of records to return
        db: Database session
    
    Returns:
        List of schedules
    """
    user_id = "default_user"  # In production, get from auth
    
    schedules = db.query(ScheduleHistory)\
        .filter(ScheduleHistory.user_id == user_id)\
        .order_by(ScheduleHistory.created_at.desc())\
        .offset(skip)\
        .limit(limit)\
        .all()
    
    return [
        {
            "id": s.id,
            "current_task_text": s.current_task_text,
            "previous_task_text": s.previous_task_text,
            "tlx_analysis": s.tlx_analysis,
            "created_at": s.created_at.isoformat()
        }
        for s in schedules
    ]


@router.get("/{schedule_id}", response_model=dict)
async def get_schedule(
    schedule_id: str,
    db: Session = Depends(get_db)
):
    """
    Get a specific schedule by ID.
    
    Args:
        schedule_id: Schedule ID
        db: Database session
    
    Returns:
        Schedule details
    """
    schedule = db.query(ScheduleHistory).filter(ScheduleHistory.id == schedule_id).first()
    
    if not schedule:
        raise HTTPException(status_code=404, detail="Schedule not found")
    
    return {
        "id": schedule.id,
        "user_id": schedule.user_id,
        "current_task": schedule.current_task,
        "previous_task": schedule.previous_task,
        "tlx_analysis": schedule.tlx_analysis,
        "generated_timetable": schedule.generated_timetable,
        "created_at": schedule.created_at.isoformat()
    }


@router.delete("/{schedule_id}")
async def delete_schedule(
    schedule_id: str,
    db: Session = Depends(get_db)
):
    """
    Delete a schedule.
    
    Args:
        schedule_id: Schedule ID
        db: Database session
    
    Returns:
        Success message
    """
    schedule = db.query(ScheduleHistory).filter(ScheduleHistory.id == schedule_id).first()
    
    if not schedule:
        raise HTTPException(status_code=404, detail="Schedule not found")
    
    db.delete(schedule)
    db.commit()
    
    return {"message": "Schedule deleted successfully"}
