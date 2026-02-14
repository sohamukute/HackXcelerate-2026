"""
Comprehensive test scenarios for cognitive scheduler.

Tests 5 real-world cognitive scenarios:
1. High Cognitive Load (hard task after hard task)
2. Low Fatigue (hard task after easy task)
3. Busy Routine (multiple fixed tasks)
4. Empty Routine (no fixed tasks)
5. Burnout Scenario (high fatigue score)

Each test validates:
- No overlapping time slots
- Fixed tasks preserved
- Breaks inserted correctly
- Chronological ordering
- Schema compliance
"""

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from cognitive_scheduler.schemas.output_schema import (
    StructuredTask, TaskCategory, TaskType, TaskDifficulty,
    RoutineTask, FreeSlot, TLXAnalysis, EnergyState
)
from cognitive_scheduler.scheduler.cognitive_scheduler import generate_timetable
from cognitive_scheduler.utils.validation_utils import validate_schedule


def test_scenario_1_high_cognitive_load():
    """
    Scenario 1: High Cognitive Load
    
    Current Task: Hard research (algorithm solving)
    Previous Task: Hard cognitive task
    Expected: Medium/Low energy, shorter blocks, more breaks
    """
    print("\n" + "=" * 70)
    print("SCENARIO 1: HIGH COGNITIVE LOAD")
    print("=" * 70)
    
    # Hard current task
    current_task = StructuredTask(
        title="Advanced Algorithm Design",
        description="Design and implement complex graph algorithms",
        category=TaskCategory.ACADEMIC,
        type=TaskType.FLEXIBLE,
        inferred_difficulty=TaskDifficulty.HARD,
        cognitive_load_score=0.90
    )
    
    # TLX: Medium energy (fatigue from previous hard task)
    tlx_analysis = TLXAnalysis(
        fatigue_score=55,  # Medium fatigue
        energy_state=EnergyState.MEDIUM
    )
    
    # Free slots
    free_slots = [
        FreeSlot(start_time="09:00", end_time="12:00", start_minutes=540, end_minutes=720),
        FreeSlot(start_time="14:00", end_time="17:00", start_minutes=840, end_minutes=1020)
    ]
    
    # Fixed tasks
    fixed_tasks = [
        RoutineTask(
            start_time="12:00", end_time="13:00",
            title="Lunch Break", description="Lunch",
            category=TaskCategory.PERSONAL, type=TaskType.FIXED,
            estimated_duration_minutes=60
        )
    ]
    
    # Generate timetable
    timetable = generate_timetable(current_task, free_slots, tlx_analysis, fixed_tasks)
    
    # Validate
    results = validate_schedule(timetable, fixed_tasks, free_slots)
    
    print(f"\n✓ Generated {len(timetable)} entries")
    print(f"✓ Valid: {results['valid']}")
    print(f"✓ Break Ratio: {results['break_ratio']:.1%}")
    print(f"✓ Realism Score: {results['realism_scores']['overall']}")
    
    # Assertions
    assert results['valid'], f"Schedule invalid: {results['errors']}"
    assert results['break_ratio'] >= 0.05, f"Insufficient breaks (got {results['break_ratio']:.1%})"
    assert len([e for e in timetable if e.type.value == "Break"]) >= 1, "Need at least one break"
    
    print("✅ SCENARIO 1 PASSED")
    return True


def test_scenario_2_low_fatigue():
    """
    Scenario 2: Low Fatigue
    
    Current Task: Hard task
    Previous Task: Light admin work
    Expected: High energy, deep work blocks (90-120 min)
    """
    print("\n" + "=" * 70)
    print("SCENARIO 2: LOW FATIGUE (OPTIMAL ENERGY)")
    print("=" * 70)
    
    # Hard current task
    current_task = StructuredTask(
        title="Machine Learning Research",
        description="Deep analysis of transformer architectures",
        category=TaskCategory.ACADEMIC,
        type=TaskType.FLEXIBLE,
        inferred_difficulty=TaskDifficulty.HARD,
        cognitive_load_score=0.85
    )
    
    # TLX: High energy (low fatigue from easy previous task)
    tlx_analysis = TLXAnalysis(
        fatigue_score=30,  # Low fatigue
        energy_state=EnergyState.HIGH
    )
    
    # Free slots with long uninterrupted time
    free_slots = [
        FreeSlot(start_time="09:00", end_time="13:00", start_minutes=540, end_minutes=780),
        FreeSlot(start_time="14:00", end_time="16:00", start_minutes=840, end_minutes=960)
    ]
    
    # Generate timetable
    timetable = generate_timetable(current_task, free_slots, tlx_analysis, [])
    
    # Validate
    results = validate_schedule(timetable, [], free_slots)
    
    print(f"\n✓ Generated {len(timetable)} entries")
    print(f"✓ Valid: {results['valid']}")
    print(f"✓ Break Ratio: {results['break_ratio']:.1%}")
    
    # Check for deep work blocks
    deep_work_entries = [e for e in timetable if e.type.value == "Deep Work"]
    assert len(deep_work_entries) >= 1, "Should have deep work with high energy"
    
    # Check first entry is deep work (longest slot)
    assert timetable[0].type.value == "Deep Work", "First entry should be deep work"
    
    print("✅ SCENARIO 2 PASSED")
    return True


def test_scenario_3_busy_routine():
    """
    Scenario 3: Busy Routine
    
    Multiple fixed tasks (meetings, gym, lunch)
    Expected: Scheduling only in free slots, no overlaps
    """
    print("\n" + "=" * 70)
    print("SCENARIO 3: BUSY ROUTINE")
    print("=" * 70)
    
    # Current task
    current_task = StructuredTask(
        title="Project Documentation",
        description="Write technical documentation",
        category=TaskCategory.WORK,
        type=TaskType.FLEXIBLE,
        inferred_difficulty=TaskDifficulty.MEDIUM,
        cognitive_load_score=0.60
    )
    
    # TLX: Medium energy
    tlx_analysis = TLXAnalysis(
        fatigue_score=45,
        energy_state=EnergyState.MEDIUM
    )
    
    # Many fixed tasks
    fixed_tasks = [
        RoutineTask(
            start_time="09:00", end_time="10:00",
            title="Team Standup", description="Daily meeting",
            category=TaskCategory.WORK, type=TaskType.FIXED,
            estimated_duration_minutes=60
        ),
        RoutineTask(
            start_time="12:00", end_time="13:00",
            title="Lunch", description="Lunch break",
            category=TaskCategory.PERSONAL, type=TaskType.FIXED,
            estimated_duration_minutes=60
        ),
        RoutineTask(
            start_time="15:00", end_time="16:00",
            title="Client Meeting", description="Weekly sync",
            category=TaskCategory.WORK, type=TaskType.FIXED,
            estimated_duration_minutes=60
        ),
        RoutineTask(
            start_time="18:00", end_time="19:00",
            title="Gym", description="Workout",
            category=TaskCategory.PHYSICAL, type=TaskType.FIXED,
            estimated_duration_minutes=60
        )
    ]
    
    # Free slots (gaps between fixed tasks)
    free_slots = [
        FreeSlot(start_time="10:00", end_time="12:00", start_minutes=600, end_minutes=720),
        FreeSlot(start_time="13:00", end_time="15:00", start_minutes=780, end_minutes=900),
        FreeSlot(start_time="16:00", end_time="18:00", start_minutes=960, end_minutes=1080)
    ]
    
    # Generate timetable
    timetable = generate_timetable(current_task, free_slots, tlx_analysis, fixed_tasks)
    
    # Validate
    results = validate_schedule(timetable, fixed_tasks, free_slots)
    
    print(f"\n✓ Generated {len(timetable)} entries")
    print(f"✓ Valid: {results['valid']}")
    print(f"✓ Fixed entries: {results['fixed_entries']}")
    
    # Critical assertions
    assert results['valid'], f"Schedule invalid: {results['errors']}"
    assert results['fixed_entries'] == len(fixed_tasks), "All fixed tasks must be preserved"
    assert len(results.get('overlaps', [])) == 0, "No overlaps allowed"
    
    # Verify all fixed tasks present
    fixed_titles = [f.title for f in fixed_tasks]
    timetable_titles = [e.title for e in timetable if e.type.value == "Fixed"]
    for title in fixed_titles:
        assert title in timetable_titles, f"Missing fixed task: {title}"
    
    print("✅ SCENARIO 3 PASSED")
    return True


def test_scenario_4_empty_routine():
    """
    Scenario 4: Empty Routine
    
    No fixed tasks
    Expected: Full-day schedule (06:00-23:00) with cognitive pacing
    """
    print("\n" + "=" * 70)
    print("SCENARIO 4: EMPTY ROUTINE (FULL DAY)")
    print("=" * 70)
    
    # Current task
    current_task = StructuredTask(
        title="Creative Writing Project",
        description="Write novel chapters",
        category=TaskCategory.PERSONAL,
        type=TaskType.FLEXIBLE,
        inferred_difficulty=TaskDifficulty.MEDIUM,
        cognitive_load_score=0.70
    )
    
    # TLX: High energy
    tlx_analysis = TLXAnalysis(
        fatigue_score=25,
        energy_state=EnergyState.HIGH
    )
    
    # Full day free (wake window)
    free_slots = [
        FreeSlot(start_time="06:00", end_time="23:00", start_minutes=360, end_minutes=1380)
    ]
    
    # Generate timetable
    timetable = generate_timetable(current_task, free_slots, tlx_analysis, [])
    
    # Validate
    results = validate_schedule(timetable, [], free_slots)
    
    print(f"\n✓ Generated {len(timetable)} entries")
    print(f"✓ Valid: {results['valid']}")
    print(f"✓ Break Ratio: {results['break_ratio']:.1%}")
    print(f"✓ Diversity Score: {results['realism_scores']['diversity']}")
    
    # Assertions
    assert results['valid'], f"Schedule invalid: {results['errors']}"
    assert len(timetable) >= 5, "Should have multiple diversified entries for full day"
    assert results['break_ratio'] >= 0.10, "Need adequate breaks for full day"
    
    # Check for task diversity
    unique_types = len(set(e.type.value for e in timetable))
    assert unique_types >= 2, "Should have diverse entry types"
    
    print("✅ SCENARIO 4 PASSED")
    return True


def test_scenario_5_burnout():
    """
    Scenario 5: Burnout
    
    High fatigue score (>70)
    Expected: Light work only, many breaks, no deep work
    """
    print("\n" + "=" * 70)
    print("SCENARIO 5: BURNOUT (HIGH FATIGUE)")
    print("=" * 70)
    
    # Current task (even if hard, should be scheduled lightly)
    current_task = StructuredTask(
        title="Code Review",
        description="Review pull requests",
        category=TaskCategory.WORK,
        type=TaskType.FLEXIBLE,
        inferred_difficulty=TaskDifficulty.MEDIUM,
        cognitive_load_score=0.65
    )
    
    # TLX: Low energy (burnout)
    tlx_analysis = TLXAnalysis(
        fatigue_score=75,  # High fatigue
        energy_state=EnergyState.LOW
    )
    
    # Free slots
    free_slots = [
        FreeSlot(start_time="09:00", end_time="12:00", start_minutes=540, end_minutes=720),
        FreeSlot(start_time="14:00", end_time="17:00", start_minutes=840, end_minutes=1020)
    ]
    
    # Generate timetable
    timetable = generate_timetable(current_task, free_slots, tlx_analysis, [])
    
    # Validate
    results = validate_schedule(timetable, [], free_slots)
    
    print(f"\n✓ Generated {len(timetable)} entries")
    print(f"✓ Valid: {results['valid']}")
    print(f"✓ Break Ratio: {results['break_ratio']:.1%}")
    
    # Critical assertions for burnout
    deep_work_count = len([e for e in timetable if e.type.value == "Deep Work"])
    assert deep_work_count == 0, "No deep work allowed during burnout"
    
    # Should have adequate breaks (adjusted for realistic scheduling)
    assert results['break_ratio'] >= 0.10, f"Need more breaks during burnout (got {results['break_ratio']:.1%})"
    
    # All work should be light intensity
    work_entries = [e for e in timetable if e.type.value not in ["Break", "Fixed"]]
    high_intensity = [e for e in work_entries if e.cognitive_intensity.value == "High"]
    assert len(high_intensity) == 0, "No high-intensity work during burnout"
    
    print("✅ SCENARIO 5 PASSED")
    return True


def run_all_scenarios():
    """Run all test scenarios."""
    print("\n" + "=" * 70)
    print("COGNITIVE SCHEDULER - COMPREHENSIVE SCENARIO TESTING")
    print("=" * 70)
    
    scenarios = [
        ("High Cognitive Load", test_scenario_1_high_cognitive_load),
        ("Low Fatigue (Optimal)", test_scenario_2_low_fatigue),
        ("Busy Routine", test_scenario_3_busy_routine),
        ("Empty Routine", test_scenario_4_empty_routine),
        ("Burnout", test_scenario_5_burnout)
    ]
    
    passed = 0
    failed = 0
    
    for name, test_func in scenarios:
        try:
            if test_func():
                passed += 1
        except AssertionError as e:
            print(f"\n❌ {name} FAILED: {str(e)}")
            import traceback
            traceback.print_exc()
            failed += 1
        except Exception as e:
            print(f"\n❌ {name} ERROR: {str(e)}")
            import traceback
            traceback.print_exc()
            failed += 1
    
    print("\n" + "=" * 70)
    print(f"RESULTS: {passed}/{len(scenarios)} scenarios passed")
    print("=" * 70)
    
    if failed > 0:
        print(f"\n⚠️  {failed} scenario(s) failed")
        return False
    else:
        print("\n✅ ALL SCENARIOS PASSED!")
        return True


if __name__ == "__main__":
    success = run_all_scenarios()
    sys.exit(0 if success else 1)
