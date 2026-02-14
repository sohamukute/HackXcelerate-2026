"""
Demonstration of enhanced cognitive scheduler with fixed tasks.

This script shows the complete timetable generation including:
- Fixed routine tasks
- Cognitive-aware flexible task scheduling
- Recovery breaks
- Full-day coverage
"""

from cognitive_scheduler.schemas.output_schema import (
    StructuredTask, TaskCategory, TaskType, TaskDifficulty,
    RoutineTask, FreeSlot, TLXAnalysis, EnergyState
)
from cognitive_scheduler.scheduler.cognitive_scheduler import generate_timetable
import json


def demo_full_day_schedule():
    """Demonstrate complete day scheduling with fixed and flexible tasks."""
    
    print("=" * 70)
    print("COGNITIVE SCHEDULER - FULL DAY TIMETABLE DEMO")
    print("=" * 70)
    print()
    
    # Define fixed routine tasks (e.g., Monday schedule)
    fixed_tasks = [
        RoutineTask(
            start_time="09:00",
            end_time="10:00",
            title="Team Standup Meeting",
            description="Daily team sync",
            category=TaskCategory.WORK,
            type=TaskType.FIXED,
            estimated_duration_minutes=60
        ),
        RoutineTask(
            start_time="12:00",
            end_time="13:00",
            title="Lunch Break",
            description="Lunch and rest",
            category=TaskCategory.PERSONAL,
            type=TaskType.FIXED,
            estimated_duration_minutes=60
        ),
        RoutineTask(
            start_time="16:00",
            end_time="17:00",
            title="Client Status Meeting",
            description="Weekly client update",
            category=TaskCategory.WORK,
            type=TaskType.FIXED,
            estimated_duration_minutes=60
        )
    ]
    
    # Define free slots (gaps between fixed tasks)
    free_slots = [
        FreeSlot(
            start_time="06:00",
            end_time="09:00",
            start_minutes=360,
            end_minutes=540
        ),
        FreeSlot(
            start_time="10:00",
            end_time="12:00",
            start_minutes=600,
            end_minutes=720
        ),
        FreeSlot(
            start_time="13:00",
            end_time="16:00",
            start_minutes=780,
            end_minutes=960
        ),
        FreeSlot(
            start_time="17:00",
            end_time="23:00",
            start_minutes=1020,
            end_minutes=1380
        )
    ]
    
    # Define current task (flexible)
    current_task = StructuredTask(
        title="Machine Learning Research Paper Analysis",
        description="Deep analysis of transformer architectures and attention mechanisms",
        category=TaskCategory.ACADEMIC,
        type=TaskType.FLEXIBLE,
        inferred_difficulty=TaskDifficulty.HARD,
        cognitive_load_score=0.85
    )
    
    # TLX analysis (high energy state)
    tlx_analysis = TLXAnalysis(
        fatigue_score=35,
        energy_state=EnergyState.HIGH
    )
    
    print("📋 INPUT SUMMARY")
    print("-" * 70)
    print(f"Current Task: {current_task.title}")
    print(f"  Difficulty: {current_task.inferred_difficulty.value}")
    print(f"  Cognitive Load: {current_task.cognitive_load_score}")
    print()
    print(f"TLX Analysis:")
    print(f"  Fatigue Score: {tlx_analysis.fatigue_score}/100")
    print(f"  Energy State: {tlx_analysis.energy_state.value}")
    print()
    print(f"Fixed Tasks: {len(fixed_tasks)}")
    for task in fixed_tasks:
        print(f"  • {task.start_time}-{task.end_time}: {task.title}")
    print()
    print(f"Free Slots: {len(free_slots)}")
    for slot in free_slots:
        duration = slot.end_minutes - slot.start_minutes
        print(f"  • {slot.start_time}-{slot.end_time} ({duration} min)")
    print()
    
    # Generate timetable
    print("🔄 GENERATING COGNITIVE-AWARE TIMETABLE...")
    print()
    
    timetable = generate_timetable(
        current_task=current_task,
        free_slots=free_slots,
        tlx_analysis=tlx_analysis,
        fixed_tasks=fixed_tasks
    )
    
    # Display results
    print("=" * 70)
    print("📅 GENERATED FULL-DAY TIMETABLE")
    print("=" * 70)
    print()
    
    total_work_time = 0
    total_break_time = 0
    total_fixed_time = 0
    
    for entry in timetable:
        # Calculate duration
        start_h, start_m = map(int, entry.start_time.split(':'))
        end_h, end_m = map(int, entry.end_time.split(':'))
        duration = (end_h * 60 + end_m) - (start_h * 60 + start_m)
        
        # Track time by type
        if entry.type.value == "Fixed":
            total_fixed_time += duration
        elif entry.type.value == "Break":
            total_break_time += duration
        else:
            total_work_time += duration
        
        # Display entry
        icon = {
            "Deep Work": "🧠",
            "Light Work": "📝",
            "Break": "☕",
            "Fixed": "📌"
        }.get(entry.type.value, "•")
        
        intensity_color = {
            "High": "🔴",
            "Medium": "🟡",
            "Low": "🟢"
        }.get(entry.cognitive_intensity.value, "")
        
        print(f"{icon} {entry.start_time}-{entry.end_time} ({duration:3d} min) | {entry.title}")
        print(f"   Type: {entry.type.value:12s} | Intensity: {intensity_color} {entry.cognitive_intensity.value}")
        print()
    
    # Summary statistics
    print("=" * 70)
    print("📊 SCHEDULE STATISTICS")
    print("=" * 70)
    print(f"Total Entries: {len(timetable)}")
    print(f"Fixed Tasks: {total_fixed_time} min ({total_fixed_time/60:.1f} hours)")
    print(f"Flexible Work: {total_work_time} min ({total_work_time/60:.1f} hours)")
    print(f"Breaks: {total_break_time} min ({total_break_time/60:.1f} hours)")
    print(f"Total Scheduled: {(total_fixed_time + total_work_time + total_break_time)/60:.1f} hours")
    print()
    
    # Validate cognitive pacing
    print("✅ COGNITIVE PACING VALIDATION")
    print("-" * 70)
    
    # Check for breaks after deep work
    deep_work_count = sum(1 for e in timetable if e.type.value == "Deep Work")
    break_count = sum(1 for e in timetable if e.type.value == "Break")
    
    print(f"Deep Work Sessions: {deep_work_count}")
    print(f"Recovery Breaks: {break_count}")
    print(f"Work-Break Ratio: {deep_work_count}:{break_count}")
    
    if break_count > 0:
        print("✓ Recovery breaks inserted for cognitive pacing")
    
    # Check energy-difficulty alignment
    high_intensity_count = sum(1 for e in timetable if e.cognitive_intensity.value == "High")
    if tlx_analysis.energy_state == EnergyState.HIGH and high_intensity_count > 0:
        print("✓ High-intensity work scheduled during high energy state")
    
    print()
    
    # Export to JSON
    timetable_json = {
        "generated_timetable": [
            {
                "start_time": entry.start_time,
                "end_time": entry.end_time,
                "title": entry.title,
                "type": entry.type.value,
                "cognitive_intensity": entry.cognitive_intensity.value
            }
            for entry in timetable
        ]
    }
    
    print("=" * 70)
    print("📄 JSON OUTPUT")
    print("=" * 70)
    print(json.dumps(timetable_json, indent=2))
    print()
    
    return timetable


if __name__ == "__main__":
    demo_full_day_schedule()
    print("\n✅ Demo completed successfully!")
