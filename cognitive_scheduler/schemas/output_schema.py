"""
Pydantic schemas for Cognitive-Aware Task Scheduler.

This module defines all data models with strict type validation to ensure
JSON schema compliance throughout the pipeline.
"""

from datetime import datetime
from enum import Enum
from typing import List, Dict, Optional
from pydantic import BaseModel, Field, field_validator


# ============================================================================
# ENUMS - Controlled Vocabularies
# ============================================================================

class TaskCategory(str, Enum):
    """Task category classification."""
    PHYSICAL = "Physical"
    ACADEMIC = "Academic"
    WORK = "Work"
    PERSONAL = "Personal"


class TaskDifficulty(str, Enum):
    """Task difficulty levels (auto-inferred by LLM)."""
    HARD = "Hard"
    MEDIUM = "Medium"
    LOW = "Low"


class TaskType(str, Enum):
    """Task type classification."""
    FIXED = "Fixed"      # From weekly routine
    FLEXIBLE = "Flexible"  # User-provided tasks


class EnergyState(str, Enum):
    """Energy state based on TLX fatigue score."""
    HIGH = "High"      # 0-39: Optimal for deep work
    MEDIUM = "Medium"  # 40-69: Focused work with breaks
    LOW = "Low"        # 70-100: Light tasks, recovery needed


class TimetableEntryType(str, Enum):
    """Type of entry in generated timetable."""
    DEEP_WORK = "Deep Work"
    LIGHT_WORK = "Light Work"
    BREAK = "Break"
    FIXED = "Fixed"


class CognitiveIntensity(str, Enum):
    """Cognitive intensity level for scheduled tasks."""
    HIGH = "High"
    MEDIUM = "Medium"
    LOW = "Low"


# ============================================================================
# INPUT MODELS
# ============================================================================

class TaskInput(BaseModel):
    """Natural language task input from user."""
    current_task_text: str = Field(..., description="User's description of current task")
    previous_task_text: str = Field(..., description="User's description of previous task")


class RoutineTask(BaseModel):
    """Single task in weekly routine (fixed schedule)."""
    start_time: str = Field(..., pattern=r"^\d{2}:\d{2}$", description="Start time in HH:MM format")
    end_time: str = Field(..., pattern=r"^\d{2}:\d{2}$", description="End time in HH:MM format")
    title: str = Field(..., min_length=1, description="Task title")
    description: str = Field(..., description="Task description")
    category: TaskCategory = Field(..., description="Task category")
    type: TaskType = Field(default=TaskType.FIXED, description="Task type (always Fixed for routine)")
    estimated_duration_minutes: int = Field(..., gt=0, description="Estimated duration in minutes")

    @field_validator('end_time')
    @classmethod
    def validate_end_after_start(cls, v, info):
        """Ensure end_time is after start_time."""
        if 'start_time' in info.data:
            start_h, start_m = map(int, info.data['start_time'].split(':'))
            end_h, end_m = map(int, v.split(':'))
            if (end_h * 60 + end_m) <= (start_h * 60 + start_m):
                raise ValueError("end_time must be after start_time")
        return v


class WeeklyRoutine(BaseModel):
    """Complete weekly routine structure."""
    user_id: str = Field(..., description="User identifier")
    weekly_routine: Dict[str, List[RoutineTask]] = Field(
        ...,
        description="Weekly schedule with days as keys"
    )

    @field_validator('weekly_routine')
    @classmethod
    def validate_days(cls, v):
        """Ensure all weekday keys are present."""
        required_days = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
        for day in required_days:
            if day not in v:
                raise ValueError(f"Missing required day: {day}")
        return v


# ============================================================================
# LLM OUTPUT MODELS
# ============================================================================

class StructuredTask(BaseModel):
    """Structured task output from LLM processing."""
    title: str = Field(..., min_length=1, description="Concise task title")
    description: str = Field(..., description="Detailed task description")
    category: TaskCategory = Field(..., description="Task category")
    type: TaskType = Field(default=TaskType.FLEXIBLE, description="Task type (always Flexible for user tasks)")
    inferred_difficulty: TaskDifficulty = Field(..., description="Auto-inferred difficulty level")
    cognitive_load_score: float = Field(
        ...,
        ge=0.0,
        le=1.0,
        description="Cognitive load score (0.0 = minimal, 1.0 = maximum)"
    )


# ============================================================================
# INTERMEDIATE PROCESSING MODELS
# ============================================================================

class FreeSlot(BaseModel):
    """Available time slot for scheduling."""
    start_time: str = Field(..., pattern=r"^\d{2}:\d{2}$", description="Start time in HH:MM format")
    end_time: str = Field(..., pattern=r"^\d{2}:\d{2}$", description="End time in HH:MM format")
    start_minutes: int = Field(..., ge=0, lt=1440, description="Start time in minutes since midnight")
    end_minutes: int = Field(..., ge=0, le=1440, description="End time in minutes since midnight")

    @field_validator('end_minutes')
    @classmethod
    def validate_end_after_start_minutes(cls, v, info):
        """Ensure end_minutes is after start_minutes."""
        if 'start_minutes' in info.data:
            if v <= info.data['start_minutes']:
                raise ValueError("end_minutes must be after start_minutes")
        return v


class TLXAnalysis(BaseModel):
    """NASA TLX-inspired fatigue analysis result."""
    fatigue_score: int = Field(
        ...,
        ge=0,
        le=100,
        description="Fatigue score (0 = no fatigue, 100 = maximum fatigue)"
    )
    energy_state: EnergyState = Field(..., description="Energy state classification")


# ============================================================================
# OUTPUT MODELS
# ============================================================================

class TimetableEntry(BaseModel):
    """Single entry in generated timetable."""
    start_time: str = Field(..., pattern=r"^\d{2}:\d{2}$", description="Start time in HH:MM format")
    end_time: str = Field(..., pattern=r"^\d{2}:\d{2}$", description="End time in HH:MM format")
    title: str = Field(..., min_length=1, description="Task or activity title")
    type: TimetableEntryType = Field(..., description="Entry type")
    cognitive_intensity: CognitiveIntensity = Field(..., description="Cognitive intensity level")


class SchedulerOutput(BaseModel):
    """Complete output from cognitive scheduler pipeline."""
    user_id: str = Field(..., description="User identifier")
    
    current_task: StructuredTask = Field(..., description="Structured current task")
    previous_task: StructuredTask = Field(..., description="Structured previous task")
    
    tlx_analysis: TLXAnalysis = Field(..., description="TLX fatigue analysis")
    
    free_slots: List[FreeSlot] = Field(..., description="Available time slots")
    
    generated_timetable: List[TimetableEntry] = Field(
        ...,
        description="Complete day timetable with scheduled tasks"
    )
    
    created_at: str = Field(..., description="ISO datetime of creation")

    class Config:
        """Pydantic configuration."""
        json_schema_extra = {
            "example": {
                "user_id": "user_123",
                "current_task": {
                    "title": "Research Paper Analysis",
                    "description": "Deep analysis of machine learning research papers",
                    "category": "Academic",
                    "type": "Flexible",
                    "inferred_difficulty": "Hard",
                    "cognitive_load_score": 0.85
                },
                "previous_task": {
                    "title": "Email Management",
                    "description": "Responding to routine emails",
                    "category": "Work",
                    "type": "Flexible",
                    "inferred_difficulty": "Low",
                    "cognitive_load_score": 0.25
                },
                "tlx_analysis": {
                    "fatigue_score": 35,
                    "energy_state": "High"
                },
                "free_slots": [
                    {
                        "start_time": "09:00",
                        "end_time": "12:00",
                        "start_minutes": 540,
                        "end_minutes": 720
                    }
                ],
                "generated_timetable": [
                    {
                        "start_time": "09:00",
                        "end_time": "10:30",
                        "title": "Research Paper Analysis",
                        "type": "Deep Work",
                        "cognitive_intensity": "High"
                    }
                ],
                "created_at": "2026-02-14T16:00:00+05:30"
            }
        }
