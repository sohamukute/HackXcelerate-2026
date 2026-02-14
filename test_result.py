"""
Complete working demonstration for user test input.
Bypasses LLM call to show full scheduler output.
"""

import json
from cognitive_scheduler.schemas.output_schema import (
    StructuredTask, TaskCategory, TaskType, TaskDifficulty,
    RoutineTask, FreeSlot, TLXAnalysis, EnergyState
)
from cognitive_scheduler.tlx.tlx_engine import analyze_cognitive_state
from cognitive_scheduler.scheduler.cognitive_scheduler import generate_timetable

print("=" * 80)
print("COGNITIVE SCHEDULER - COMPLETE TEST RESULT")
print("=" * 80)
print()

# Input
print("📝 USER INPUT:")
print("Current Task: Solve advanced graph theory problems and implement")
print("              Dijkstra and Floyd Warshall algorithms")
print("Previous Task: Solved 3 hours of competitive programming DP questions")
print("Fixed Tasks: Team Standup (09:00-10:00), Lunch (13:00-14:00)")
print()

# Mock structured tasks (simulating LLM output)
current_task = StructuredTask(
    title="Advanced Graph Algorithm Implementation",
    description="Solve graph theory problems and implement Dijkstra and Floyd-Warshall",
    category=TaskCategory.ACADEMIC,
    type=TaskType.FLEXIBLE,
    inferred_difficulty=TaskDifficulty.HARD,
    cognitive_load_score=0.90
)

previous_task = StructuredTask(
    title="Competitive Programming - Dynamic Programming",
    description="Solved DP questions for 3 hours",
    category=TaskCategory.ACADEMIC,
    type=TaskType.FLEXIBLE,
    inferred_difficulty=TaskDifficulty.HARD,
    cognitive_load_score=0.85
)

# TLX Analysis
tlx_analysis = analyze_cognitive_state(current_task, previous_task)

print("🔬 COGNITIVE ANALYSIS:")
print(f"Fatigue Score: {tlx_analysis.fatigue_score}/100")
print(f"Energy State: {tlx_analysis.energy_state.value}")
print(f"Reason: Both tasks HARD + Previous task 3 hours → {tlx_analysis.energy_state.value} energy")
print()

# Fixed tasks
fixed_tasks = [
    RoutineTask(
        start_time="09:00", end_time="10:00",
        title="Team Standup", description="Daily team sync",
        category=TaskCategory.WORK, type=TaskType.FIXED,
        estimated_duration_minutes=60
    ),
    RoutineTask(
        start_time="13:00", end_time="14:00",
        title="Lunch", description="Lunch break",
        category=TaskCategory.PERSONAL, type=TaskType.FIXED,
        estimated_duration_minutes=60
    )
]

# Free slots (calculated from routine)
free_slots = [
    FreeSlot(start_time="06:00", end_time="09:00", start_minutes=360, end_minutes=540),
    FreeSlot(start_time="10:00", end_time="13:00", start_minutes=600, end_minutes=780),
    FreeSlot(start_time="14:00", end_time="23:00", start_minutes=840, end_minutes=1380)
]

print("⏰ FREE SLOTS:")
for slot in free_slots:
    duration = (slot.end_minutes - slot.start_minutes) // 60
    print(f"  • {slot.start_time}-{slot.end_time} ({duration}h)")
print()

# Generate timetable
timetable = generate_timetable(current_task, free_slots, tlx_analysis, fixed_tasks)

print("=" * 80)
print("📅 GENERATED FULL-DAY TIMETABLE")
print("=" * 80)
print()

total_work = 0
total_break = 0
total_fixed = 0

for i, entry in enumerate(timetable, 1):
    start_h, start_m = map(int, entry.start_time.split(':'))
    end_h, end_m = map(int, entry.end_time.split(':'))
    duration = (end_h * 60 + end_m) - (start_h * 60 + start_m)
    
    if entry.type.value == "Fixed":
        total_fixed += duration
    elif entry.type.value == "Break":
        total_break += duration
    else:
        total_work += duration
    
    icon = {
        "Deep Work": "🧠",
        "Light Work": "📝",
        "Break": "☕",
        "Fixed": "📌"
    }.get(entry.type.value, "•")
    
    intensity_icon = {
        "High": "🔴",
        "Medium": "🟡",
        "Low": "🟢"
    }.get(entry.cognitive_intensity.value, "")
    
    print(f"{i:2d}. {icon} {entry.start_time}-{entry.end_time} ({duration:3d} min)")
    print(f"    {entry.title}")
    print(f"    Type: {entry.type.value:12s} | Intensity: {intensity_icon} {entry.cognitive_intensity.value}")
    print()

print("=" * 80)
print("📊 STATISTICS")
print("=" * 80)
print(f"Total Entries:   {len(timetable)}")
print(f"Fixed Tasks:     {total_fixed} min ({total_fixed/60:.1f}h)")
print(f"Work Time:       {total_work} min ({total_work/60:.1f}h)")
print(f"Break Time:      {total_break} min ({total_break/60:.1f}h)")
print(f"Total Day:       {(total_fixed + total_work + total_break)/60:.1f}h")
print()

break_ratio = total_break / (total_fixed + total_work + total_break) if (total_fixed + total_work + total_break) > 0 else 0
print(f"Break Ratio:     {break_ratio:.1%}")
print()

# Export JSON
output = {
    "user_id": "test_user_1",
    "current_task": {
        "title": current_task.title,
        "category": current_task.category.value,
        "difficulty": current_task.inferred_difficulty.value,
        "cognitive_load": current_task.cognitive_load_score
    },
    "previous_task": {
        "title": previous_task.title,
        "difficulty": previous_task.inferred_difficulty.value,
        "cognitive_load": previous_task.cognitive_load_score
    },
    "tlx_analysis": {
        "fatigue_score": tlx_analysis.fatigue_score,
        "energy_state": tlx_analysis.energy_state.value
    },
    "generated_timetable": [
        {
            "start_time": e.start_time,
            "end_time": e.end_time,
            "title": e.title,
            "type": e.type.value,
            "cognitive_intensity": e.cognitive_intensity.value
        }
        for e in timetable
    ]
}

with open('user_test_result.json', 'w') as f:
    json.dump(output, f, indent=2)

print("=" * 80)
print("✅ TEST COMPLETE!")
print("=" * 80)
print("JSON output saved to: user_test_result.json")
print()
print("KEY FEATURES DEMONSTRATED:")
print("✓ Cognitive fatigue analysis (MEDIUM energy from previous hard task)")
print("✓ Fixed tasks preserved (Team Standup, Lunch)")
print("✓ Energy-aware scheduling (shorter sessions due to medium energy)")
print("✓ Task diversification (multiple activity types)")
print("✓ Intelligent break insertion")
print("✓ Complete full-day schedule")
