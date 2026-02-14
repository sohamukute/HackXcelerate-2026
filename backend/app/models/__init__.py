"""
Database models for Cognitive Scheduler.
"""

from sqlalchemy import Column, String, DateTime, Text, JSON, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
import uuid
from datetime import datetime

from ..database import Base


class User(Base):
    """User model."""
    
    __tablename__ = "users"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    email = Column(String, unique=True, index=True, nullable=False)
    username = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    routines = relationship("WeeklyRoutine", back_populates="user", cascade="all, delete-orphan")
    schedules = relationship("ScheduleHistory", back_populates="user", cascade="all, delete-orphan")


class WeeklyRoutine(Base):
    """Weekly routine model."""
    
    __tablename__ = "weekly_routines"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    day_of_week = Column(String, nullable=False)  # monday, tuesday, etc.
    tasks = Column(JSON, nullable=False)  # List of routine tasks
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="routines")


class ScheduleHistory(Base):
    """Schedule history model."""
    
    __tablename__ = "schedule_history"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    current_task_text = Column(Text, nullable=False)
    previous_task_text = Column(Text, nullable=False)
    generated_timetable = Column(JSON, nullable=False)
    tlx_analysis = Column(JSON, nullable=False)
    current_task = Column(JSON, nullable=True)  # Structured task
    previous_task = Column(JSON, nullable=True)  # Structured task
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="schedules")
