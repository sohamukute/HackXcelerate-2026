"""
Unit tests for cognitive scheduler modules (without LLM).

Tests the deterministic components: schemas, time utils, slot generator, TLX engine.
"""

import sys
from datetime import datetime


def test_schemas():
    """Test Pydantic schema validation."""
    print("Testing Schemas...")
    from cognitive_scheduler.schemas.output_schema import (
        StructuredTask, TaskCategory, TaskDifficulty, TaskType,
        TLXAnalysis, EnergyState, FreeSlot, TimetableEntry,
        TimetableEntryType, CognitiveIntensity
    )
    
    # Test StructuredTask
    task = StructuredTask(
        title="Test Task",
        description="A test task",
        category=TaskCategory.WORK,
        type=TaskType.FLEXIBLE,
        inferred_difficulty=TaskDifficulty.HARD,
        cognitive_load_score=0.85
    )
    assert task.cognitive_load_score == 0.85
    assert task.inferred_difficulty == TaskDifficulty.HARD
    
    # Test TLXAnalysis
    tlx = TLXAnalysis(fatigue_score=45, energy_state=EnergyState.MEDIUM)
    assert tlx.fatigue_score == 45
    assert tlx.energy_state == EnergyState.MEDIUM
    
    print("  ✓ Schemas validated successfully")
    return True


def test_time_utils():
    """Test time utility functions."""
    print("\nTesting Time Utilities...")
    from cognitive_scheduler.utils.time_utils import (
        time_to_minutes, minutes_to_time, merge_intervals,
        get_current_weekday, calculate_duration_minutes
    )
    
    # Test time conversions
    assert time_to_minutes("09:30") == 570
    assert time_to_minutes("00:00") == 0
    assert time_to_minutes("23:59") == 1439
    
    assert minutes_to_time(570) == "09:30"
    assert minutes_to_time(0) == "00:00"
    assert minutes_to_time(1439) == "23:59"
    
    # Test interval merging
    intervals = [(60, 120), (90, 150), (200, 250)]
    merged = merge_intervals(intervals)
    assert merged == [(60, 150), (200, 250)]
    
    # Test adjacent intervals
    intervals = [(60, 120), (120, 180)]
    merged = merge_intervals(intervals)
    assert merged == [(60, 180)]
    
    # Test duration calculation
    assert calculate_duration_minutes("09:00", "10:30") == 90
    
    # Test weekday detection
    weekday = get_current_weekday()
    assert weekday in ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
    
    print("  ✓ Time utilities working correctly")
    return True


def test_slot_generator():
    """Test free slot generation."""
    print("\nTesting Slot Generator...")
    from cognitive_scheduler.routine.slot_generator import (
        extract_busy_intervals, calculate_free_slots, generate_free_slots_for_day
    )
    from cognitive_scheduler.schemas.output_schema import RoutineTask, TaskCategory, TaskType
    
    # Create test routine tasks
    tasks = [
        RoutineTask(
            start_time="09:00",
            end_time="10:00",
            title="Meeting",
            description="Test meeting",
            category=TaskCategory.WORK,
            type=TaskType.FIXED,
            estimated_duration_minutes=60
        ),
        RoutineTask(
            start_time="14:00",
            end_time="15:30",
            title="Another Meeting",
            description="Test meeting 2",
            category=TaskCategory.WORK,
            type=TaskType.FIXED,
            estimated_duration_minutes=90
        )
    ]
    
    # Extract busy intervals
    busy = extract_busy_intervals(tasks)
    assert len(busy) == 2
    assert busy[0] == (540, 600)  # 09:00-10:00
    assert busy[1] == (840, 930)  # 14:00-15:30
    
    # Calculate free slots
    free_slots = calculate_free_slots(busy)
    assert len(free_slots) >= 2  # At least before first meeting and between meetings
    
    # Test with empty routine
    weekly_routine = {
        "monday": [],
        "tuesday": [],
        "wednesday": [],
        "thursday": [],
        "friday": [],
        "saturday": [],
        "sunday": []
    }
    
    slots = generate_free_slots_for_day(weekly_routine, "wednesday")
    assert len(slots) == 1  # Entire day free
    assert slots[0].start_time == "06:00"
    assert slots[0].end_time == "23:00"
    
    print("  ✓ Slot generator working correctly")
    return True


def test_tlx_engine():
    """Test TLX fatigue analysis."""
    print("\nTesting TLX Engine...")
    from cognitive_scheduler.tlx.tlx_engine import (
        calculate_mental_demand, calculate_effort, calculate_temporal_demand,
        calculate_frustration, calculate_fatigue_score, classify_energy_state,
        analyze_cognitive_state
    )
    from cognitive_scheduler.schemas.output_schema import (
        StructuredTask, TaskCategory, TaskType, TaskDifficulty, EnergyState
    )
    
    # Create test tasks
    hard_task = StructuredTask(
        title="Hard Task",
        description="Complex work",
        category=TaskCategory.ACADEMIC,
        type=TaskType.FLEXIBLE,
        inferred_difficulty=TaskDifficulty.HARD,
        cognitive_load_score=0.85
    )
    
    easy_task = StructuredTask(
        title="Easy Task",
        description="Simple work",
        category=TaskCategory.WORK,
        type=TaskType.FLEXIBLE,
        inferred_difficulty=TaskDifficulty.LOW,
        cognitive_load_score=0.25
    )
    
    # Test mental demand
    assert calculate_mental_demand(hard_task) == 85.0
    assert calculate_mental_demand(easy_task) == 25.0
    
    # Test effort
    assert calculate_effort(hard_task) == 85.0
    
    # Test temporal demand
    assert calculate_temporal_demand(hard_task) == 80.0
    assert calculate_temporal_demand(easy_task) == 20.0
    
    # Test frustration
    frustration = calculate_frustration(hard_task, hard_task)
    assert frustration == 70.0  # Both high cognitive
    
    frustration = calculate_frustration(easy_task, easy_task)
    assert frustration == 10.0  # Both low cognitive
    
    # Test fatigue score calculation
    fatigue = calculate_fatigue_score(hard_task, easy_task)
    assert 0 <= fatigue <= 100
    
    # Test energy state classification
    assert classify_energy_state(25) == EnergyState.HIGH
    assert classify_energy_state(55) == EnergyState.MEDIUM
    assert classify_energy_state(85) == EnergyState.LOW
    
    # Test complete analysis
    analysis = analyze_cognitive_state(hard_task, easy_task)
    assert analysis.fatigue_score >= 0
    assert analysis.fatigue_score <= 100
    assert analysis.energy_state in [EnergyState.HIGH, EnergyState.MEDIUM, EnergyState.LOW]
    
    print("  ✓ TLX engine working correctly")
    print(f"    • Hard task after easy task: Fatigue={analysis.fatigue_score}, Energy={analysis.energy_state.value}")
    
    # Test reverse scenario
    analysis2 = analyze_cognitive_state(easy_task, hard_task)
    print(f"    • Easy task after hard task: Fatigue={analysis2.fatigue_score}, Energy={analysis2.energy_state.value}")
    
    return True


def test_cognitive_scheduler():
    """Test cognitive scheduler logic."""
    print("\nTesting Cognitive Scheduler...")
    from cognitive_scheduler.scheduler.cognitive_scheduler import (
        determine_work_duration, determine_entry_type, determine_cognitive_intensity,
        generate_timetable
    )
    from cognitive_scheduler.schemas.output_schema import (
        StructuredTask, TaskCategory, TaskType, TaskDifficulty,
        FreeSlot, TLXAnalysis, EnergyState, TimetableEntryType, CognitiveIntensity
    )
    
    # Test work duration determination
    duration = determine_work_duration(TaskDifficulty.HARD, EnergyState.HIGH, 150)
    assert 90 <= duration <= 120  # Deep work range
    
    duration = determine_work_duration(TaskDifficulty.MEDIUM, EnergyState.MEDIUM, 150)
    assert 60 <= duration <= 90  # Focused work range
    
    duration = determine_work_duration(TaskDifficulty.LOW, EnergyState.LOW, 150)
    assert 30 <= duration <= 45  # Light work range
    
    # Test entry type determination
    entry_type = determine_entry_type(TaskDifficulty.HARD, EnergyState.HIGH)
    assert entry_type == TimetableEntryType.DEEP_WORK
    
    # Test cognitive intensity
    intensity = determine_cognitive_intensity(TaskDifficulty.HARD, EnergyState.HIGH)
    assert intensity == CognitiveIntensity.HIGH
    
    # Test timetable generation
    task = StructuredTask(
        title="Research Task",
        description="Deep research work",
        category=TaskCategory.ACADEMIC,
        type=TaskType.FLEXIBLE,
        inferred_difficulty=TaskDifficulty.HARD,
        cognitive_load_score=0.85
    )
    
    free_slots = [
        FreeSlot(
            start_time="09:00",
            end_time="12:00",
            start_minutes=540,
            end_minutes=720
        ),
        FreeSlot(
            start_time="14:00",
            end_time="16:00",
            start_minutes=840,
            end_minutes=960
        )
    ]
    
    tlx_analysis = TLXAnalysis(fatigue_score=35, energy_state=EnergyState.HIGH)
    
    timetable = generate_timetable(task, free_slots, tlx_analysis)
    assert len(timetable) > 0
    assert timetable[0].title == "Research Task"
    
    print("  ✓ Cognitive scheduler working correctly")
    print(f"    • Generated {len(timetable)} timetable entries")
    
    return True


def run_all_tests():
    """Run all unit tests."""
    print("=" * 70)
    print("COGNITIVE SCHEDULER - UNIT TESTS")
    print("=" * 70)
    print()
    
    tests = [
        ("Schemas", test_schemas),
        ("Time Utilities", test_time_utils),
        ("Slot Generator", test_slot_generator),
        ("TLX Engine", test_tlx_engine),
        ("Cognitive Scheduler", test_cognitive_scheduler)
    ]
    
    passed = 0
    failed = 0
    
    for name, test_func in tests:
        try:
            if test_func():
                passed += 1
        except Exception as e:
            print(f"  ✗ {name} FAILED: {str(e)}")
            import traceback
            traceback.print_exc()
            failed += 1
    
    print("\n" + "=" * 70)
    print(f"RESULTS: {passed} passed, {failed} failed")
    print("=" * 70)
    
    return failed == 0


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
