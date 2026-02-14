"""
Test script for user-provided input.
Tests the complete cognitive scheduler pipeline with real scenario.
"""

import json
from cognitive_scheduler.pipeline.main_orchestrator import run_scheduler

# User-provided test input
test_input_1 = {
    "current_task_text": "Solve advanced graph theory problems and implement Dijkstra and Floyd Warshall algorithms",
    "previous_task_text": "Solved 3 hours of competitive programming dynamic programming questions",
    "weekly_routine": {
        "monday": [
            {
                "start_time": "09:00",
                "end_time": "10:00",
                "title": "Team Standup",
                "description": "Daily team sync",
                "category": "Work",
                "type": "Fixed",
                "estimated_duration_minutes": 60
            },
            {
                "start_time": "13:00",
                "end_time": "14:00",
                "title": "Lunch",
                "description": "Lunch break",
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
    },
    "user_id": "test_user_1"
}

print("=" * 80)
print("COGNITIVE SCHEDULER - USER TEST INPUT")
print("=" * 80)
print()

print("📝 INPUT SUMMARY:")
print(f"Current Task: {test_input_1['current_task_text']}")
print(f"Previous Task: {test_input_1['previous_task_text']}")
print(f"Fixed Tasks: {len(test_input_1['weekly_routine']['monday'])} on Monday")
print()

print("🔄 Running scheduler pipeline...")
print()

try:
    # Run the scheduler
    result = run_scheduler(
        current_task_text=test_input_1["current_task_text"],
        previous_task_text=test_input_1["previous_task_text"],
        weekly_routine=test_input_1["weekly_routine"],
        user_id=test_input_1["user_id"]
    )
    
    print("\n" + "=" * 80)
    print("✅ SCHEDULER OUTPUT - GENERATED TIMETABLE")
    print("=" * 80)
    print()
    
    # Display timetable
    print("📅 FULL DAY SCHEDULE:")
    print()
    
    total_work = 0
    total_break = 0
    total_fixed = 0
    
    for i, entry in enumerate(result['generated_timetable'], 1):
        # Calculate duration
        start_h, start_m = map(int, entry['start_time'].split(':'))
        end_h, end_m = map(int, entry['end_time'].split(':'))
        duration = (end_h * 60 + end_m) - (start_h * 60 + start_m)
        
        # Track time
        if entry['type'] == "Fixed":
            total_fixed += duration
        elif entry['type'] == "Break":
            total_break += duration
        else:
            total_work += duration
        
        # Icon mapping
        icon = {
            "Deep Work": "🧠",
            "Light Work": "📝",
            "Break": "☕",
            "Fixed": "📌"
        }.get(entry['type'], "•")
        
        intensity_icon = {
            "High": "🔴",
            "Medium": "🟡",
            "Low": "🟢"
        }.get(entry['cognitive_intensity'], "")
        
        print(f"{i:2d}. {icon} {entry['start_time']}-{entry['end_time']} ({duration:3d} min)")
        print(f"    {entry['title']}")
        print(f"    Type: {entry['type']:12s} | Intensity: {intensity_icon} {entry['cognitive_intensity']}")
        print()
    
    # Summary statistics
    print("=" * 80)
    print("📊 SCHEDULE STATISTICS")
    print("=" * 80)
    print(f"Total Entries: {len(result['generated_timetable'])}")
    print(f"Fixed Tasks:   {total_fixed} min ({total_fixed/60:.1f} hours)")
    print(f"Work Time:     {total_work} min ({total_work/60:.1f} hours)")
    print(f"Break Time:    {total_break} min ({total_break/60:.1f} hours)")
    print(f"Total Scheduled: {(total_fixed + total_work + total_break)/60:.1f} hours")
    print()
    
    # TLX Analysis
    print("=" * 80)
    print("🔬 COGNITIVE ANALYSIS (NASA TLX)")
    print("=" * 80)
    print(f"Fatigue Score: {result['tlx_analysis']['fatigue_score']}/100")
    print(f"Energy State:  {result['tlx_analysis']['energy_state']}")
    print()
    
    # Task Analysis
    print("=" * 80)
    print("🎯 TASK ANALYSIS (LLM-Structured)")
    print("=" * 80)
    print(f"Current Task:")
    print(f"  Title: {result['current_task']['title']}")
    print(f"  Category: {result['current_task']['category']}")
    print(f"  Difficulty: {result['current_task']['inferred_difficulty']}")
    print(f"  Cognitive Load: {result['current_task']['cognitive_load_score']:.2f}")
    print()
    print(f"Previous Task:")
    print(f"  Title: {result['previous_task']['title']}")
    print(f"  Difficulty: {result['previous_task']['inferred_difficulty']}")
    print(f"  Cognitive Load: {result['previous_task']['cognitive_load_score']:.2f}")
    print()
    
    # Save full JSON output
    with open('test_output.json', 'w') as f:
        json.dump(result, f, indent=2)
    
    print("=" * 80)
    print("✅ TEST COMPLETED SUCCESSFULLY!")
    print("=" * 80)
    print(f"Full JSON output saved to: test_output.json")
    print()
    
except Exception as e:
    print(f"\n❌ ERROR: {str(e)}")
    import traceback
    traceback.print_exc()
