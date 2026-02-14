"""
Pydantic schemas for API request/response validation.
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime


# User Schemas
class UserBase(BaseModel):
    email: str
    username: str


class UserCreate(UserBase):
    password: str


class UserResponse(UserBase):
    id: str
    created_at: datetime
    
    class Config:
        from_attributes = True


# Routine Schemas
class RoutineTaskSchema(BaseModel):
    start_time: str
    end_time: str
    title: str
    description: str
    category: str
    type: str = "Fixed"
    estimated_duration_minutes: int


class WeeklyRoutineSchema(BaseModel):
    monday: List[RoutineTaskSchema] = []
    tuesday: List[RoutineTaskSchema] = []
    wednesday: List[RoutineTaskSchema] = []
    thursday: List[RoutineTaskSchema] = []
    friday: List[RoutineTaskSchema] = []
    saturday: List[RoutineTaskSchema] = []
    sunday: List[RoutineTaskSchema] = []


class WeeklyRoutineUpdate(BaseModel):
    weekly_routine: WeeklyRoutineSchema


# Schedule Schemas
class ScheduleRequest(BaseModel):
    current_task_text: str = Field(..., description="Description of current task")
    previous_task_text: str = Field(..., description="Description of previous task")
    weekly_routine: Optional[WeeklyRoutineSchema] = None
    use_gemini: bool = False


class TimetableEntry(BaseModel):
    start_time: str
    end_time: str
    title: str
    type: str
    cognitive_intensity: str


class TLXAnalysisResponse(BaseModel):
    fatigue_score: int
    energy_state: str


class ScheduleResponse(BaseModel):
    id: str
    user_id: str
    current_task: Dict[str, Any]
    previous_task: Dict[str, Any]
    tlx_analysis: TLXAnalysisResponse
    generated_timetable: List[TimetableEntry]
    created_at: datetime
    
    class Config:
        from_attributes = True


# Auth Schemas
class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    username: Optional[str] = None
