"""
Scheduler service - integrates with existing cognitive scheduler.
"""

import sys
import os

# Add parent directory to path to import cognitive_scheduler
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..')))

from cognitive_scheduler.pipeline.main_orchestrator import run_scheduler as run_cognitive_scheduler
from cognitive_scheduler.schemas.output_schema import StructuredTask, TLXAnalysis
from typing import Dict, Any


class SchedulerService:
    """Service for generating cognitive-aware schedules."""
    
    @staticmethod
    def generate_schedule(
        current_task_text: str,
        previous_task_text: str,
        weekly_routine: Dict[str, Any],
        user_id: str,
        use_gemini: bool = False
    ) -> Dict[str, Any]:
        """
        Generate a cognitive-aware schedule.
        
        Args:
            current_task_text: Description of current task
            previous_task_text: Description of previous task
            weekly_routine: Weekly routine dictionary
            user_id: User ID
            use_gemini: Whether to use Gemini API
        
        Returns:
            Dict containing schedule data
        """
        try:
            # Call the existing scheduler
            result = run_cognitive_scheduler(
                current_task_text=current_task_text,
                previous_task_text=previous_task_text,
                weekly_routine=weekly_routine,
                user_id=user_id
            )
            
            return result
            
        except Exception as e:
            raise ValueError(f"Failed to generate schedule: {str(e)}")
    
    @staticmethod
    def format_schedule_for_db(schedule_result: Dict[str, Any]) -> Dict[str, Any]:
        """
        Format schedule result for database storage.
        
        Args:
            schedule_result: Raw schedule result from orchestrator
        
        Returns:
            Formatted dict for database
        """
        return {
            "current_task": schedule_result.get("current_task"),
            "previous_task": schedule_result.get("previous_task"),
            "tlx_analysis": schedule_result.get("tlx_analysis"),
            "generated_timetable": schedule_result.get("generated_timetable"),
            "free_slots": schedule_result.get("free_slots", [])
        }
