"""
Main orchestrator pipeline for Cognitive-Aware Task Scheduler.

Executes the complete pipeline in strict order:
1. Parse inputs
2. Structure tasks (LLM)
3. Detect day and extract routine
4. Generate free slots
5. Analyze cognitive state (TLX)
6. Generate timetable
7. Validate and return output
"""

from typing import Dict
from cognitive_scheduler.schemas.output_schema import (
    WeeklyRoutine,
    SchedulerOutput,
    RoutineTask
)
from cognitive_scheduler.llm.task_structuring_chain import structure_tasks
from cognitive_scheduler.routine.slot_generator import generate_free_slots_for_day
from cognitive_scheduler.tlx.tlx_engine import analyze_cognitive_state
from cognitive_scheduler.scheduler.cognitive_scheduler import generate_timetable
from cognitive_scheduler.utils.time_utils import get_current_iso_datetime, get_current_weekday


def run_scheduler(
    current_task_text: str,
    previous_task_text: str,
    weekly_routine: dict,
    user_id: str = "default_user",
    api_key: str = None
) -> dict:
    """
    Execute complete cognitive-aware scheduling pipeline.
    
    Pipeline Steps:
        1. Validate inputs
        2. Structure tasks using LLM (single call)
        3. Detect current day and extract routine
        4. Generate free time slots (rule-based)
        5. Analyze cognitive state with TLX (mathematical)
        6. Generate full-day timetable (cognitive-aware)
        7. Validate output schema
        8. Return structured JSON
    
    Args:
        current_task_text: Natural language description of current task
        previous_task_text: Natural language description of previous task
        weekly_routine: Weekly routine dictionary (see schema)
        user_id: User identifier (default: "default_user")
        api_key: OpenAI API key (optional, uses OPENAI_API_KEY env var if not provided)
    
    Returns:
        dict: Complete scheduler output matching SchedulerOutput schema
    
    Raises:
        ValueError: If inputs are invalid or pipeline fails
    
    Example:
        >>> result = run_scheduler(
        ...     current_task_text="Analyze ML research papers in depth",
        ...     previous_task_text="Responded to routine emails",
        ...     weekly_routine={
        ...         "monday": [...],
        ...         "tuesday": [],
        ...         ...
        ...     },
        ...     user_id="user_123"
        ... )
        >>> result['tlx_analysis']['energy_state']
        'High'
        >>> len(result['generated_timetable'])
        5
    """
    
    # ========================================================================
    # STEP 1: VALIDATE INPUTS
    # ========================================================================
    
    if not current_task_text or not current_task_text.strip():
        raise ValueError("current_task_text cannot be empty")
    
    if not previous_task_text or not previous_task_text.strip():
        raise ValueError("previous_task_text cannot be empty")
    
    # Validate weekly routine structure
    try:
        routine_model = WeeklyRoutine(
            user_id=user_id,
            weekly_routine=weekly_routine
        )
    except Exception as e:
        raise ValueError(f"Invalid weekly_routine format: {str(e)}")
    
    # ========================================================================
    # STEP 2: STRUCTURE TASKS (SINGLE LLM CALL)
    # ========================================================================
    
    print("🧠 Structuring tasks with LLM...")
    try:
        current_task, previous_task = structure_tasks(
            current_task_text=current_task_text,
            previous_task_text=previous_task_text,
            api_key=api_key
        )
        print(f"   ✓ Current: {current_task.title} ({current_task.inferred_difficulty.value})")
        print(f"   ✓ Previous: {previous_task.title} ({previous_task.inferred_difficulty.value})")
    except Exception as e:
        raise ValueError(f"Task structuring failed: {str(e)}")
    
    # ========================================================================
    # STEP 3: DETECT DAY AND EXTRACT ROUTINE
    # ========================================================================
    
    current_day = get_current_weekday()
    print(f"\n📅 Detected current day: {current_day.capitalize()}")
    
    # Get routine for current day
    day_routine = routine_model.weekly_routine.get(current_day, [])
    print(f"   ✓ Found {len(day_routine)} fixed tasks in routine")
    
    # ========================================================================
    # STEP 4: GENERATE FREE SLOTS (RULE-BASED)
    # ========================================================================
    
    print("\n⏰ Calculating free time slots...")
    free_slots = generate_free_slots_for_day(
        weekly_routine=routine_model.weekly_routine,
        target_day=current_day
    )
    print(f"   ✓ Found {len(free_slots)} free slots")
    for slot in free_slots:
        duration = slot.end_minutes - slot.start_minutes
        print(f"      • {slot.start_time} - {slot.end_time} ({duration} min)")
    
    # ========================================================================
    # STEP 5: ANALYZE COGNITIVE STATE (TLX)
    # ========================================================================
    
    print("\n🔬 Analyzing cognitive state (NASA TLX)...")
    tlx_analysis = analyze_cognitive_state(
        current_task=current_task,
        previous_task=previous_task
    )
    print(f"   ✓ Fatigue Score: {tlx_analysis.fatigue_score}/100")
    print(f"   ✓ Energy State: {tlx_analysis.energy_state.value}")
    
    # ========================================================================
    # STEP 6: GENERATE TIMETABLE (COGNITIVE-AWARE)
    # ========================================================================
    
    print("\n📋 Generating cognitive-aware timetable...")
    timetable = generate_timetable(
        current_task=current_task,
        free_slots=free_slots,
        tlx_analysis=tlx_analysis,
        fixed_tasks=day_routine  # Include fixed routine tasks
    )
    print(f"   ✓ Generated {len(timetable)} timetable entries")
    for entry in timetable:
        print(f"      • {entry.start_time}-{entry.end_time}: {entry.title} [{entry.type.value}]")
    
    # ========================================================================
    # STEP 7: VALIDATE AND RETURN OUTPUT
    # ========================================================================
    
    print("\n✅ Validating output schema...")
    output = SchedulerOutput(
        user_id=user_id,
        current_task=current_task,
        previous_task=previous_task,
        tlx_analysis=tlx_analysis,
        free_slots=free_slots,
        generated_timetable=timetable,
        created_at=get_current_iso_datetime()
    )
    
    print("   ✓ Schema validation passed")
    print("\n🎉 Pipeline completed successfully!\n")
    
    # Return as dictionary for JSON serialization
    return output.model_dump()


# ============================================================================
# CLI INTERFACE (for testing)
# ============================================================================

if __name__ == "__main__":
    import json
    import sys
    
    print("=" * 70)
    print("COGNITIVE-AWARE TASK SCHEDULER")
    print("=" * 70)
    print()
    
    # Example usage
    example_routine = {
        "monday": [
            {
                "start_time": "09:00",
                "end_time": "10:00",
                "title": "Team Standup",
                "description": "Daily team sync meeting",
                "category": "Work",
                "type": "Fixed",
                "estimated_duration_minutes": 60
            },
            {
                "start_time": "14:00",
                "end_time": "15:00",
                "title": "Lunch Break",
                "description": "Lunch and rest",
                "category": "Personal",
                "type": "Fixed",
                "estimated_duration_minutes": 60
            }
        ],
        "tuesday": [],
        "wednesday": [],
        "thursday": [],
        "friday": [],
        "saturday": [],
        "sunday": []
    }
    
    try:
        result = run_scheduler(
            current_task_text="Deep analysis of machine learning research papers on transformers and attention mechanisms",
            previous_task_text="Responded to routine emails and Slack messages",
            weekly_routine=example_routine,
            user_id="demo_user"
        )
        
        print("\n" + "=" * 70)
        print("FINAL OUTPUT (JSON)")
        print("=" * 70)
        print(json.dumps(result, indent=2))
        
    except Exception as e:
        print(f"\n❌ Error: {str(e)}", file=sys.stderr)
        sys.exit(1)
