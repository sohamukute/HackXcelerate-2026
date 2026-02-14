"""
Validation utilities for cognitive scheduler timetables.

Provides functions to validate schedule correctness, detect overlaps,
and calculate realism metrics for generated timetables.
"""

from typing import List, Tuple, Dict
from ..schemas.output_schema import TimetableEntry, FreeSlot, RoutineTask
from ..utils.time_utils import time_to_minutes


def check_time_overlaps(entries: List[TimetableEntry]) -> List[Tuple[TimetableEntry, TimetableEntry]]:
    """
    Check for overlapping time entries in the timetable.
    
    Args:
        entries: List of timetable entries to check
    
    Returns:
        List of tuples containing overlapping entry pairs (empty if no overlaps)
    
    Example:
        >>> entries = [entry1, entry2, entry3]
        >>> overlaps = check_time_overlaps(entries)
        >>> len(overlaps)
        0  # No overlaps
    """
    overlaps = []
    
    for i, entry1 in enumerate(entries):
        start1 = time_to_minutes(entry1.start_time)
        end1 = time_to_minutes(entry1.end_time)
        
        for entry2 in entries[i+1:]:
            start2 = time_to_minutes(entry2.start_time)
            end2 = time_to_minutes(entry2.end_time)
            
            # Check for overlap: start1 < end2 AND start2 < end1
            if start1 < end2 and start2 < end1:
                overlaps.append((entry1, entry2))
    
    return overlaps


def validate_fixed_tasks_preserved(
    original_fixed: List[RoutineTask],
    timetable: List[TimetableEntry]
) -> Tuple[bool, List[str]]:
    """
    Validate that all fixed tasks appear unchanged in the timetable.
    
    Args:
        original_fixed: Original fixed routine tasks
        timetable: Generated timetable entries
    
    Returns:
        Tuple of (all_preserved: bool, missing_tasks: List[str])
    
    Example:
        >>> valid, missing = validate_fixed_tasks_preserved(fixed_tasks, timetable)
        >>> valid
        True
    """
    missing_tasks = []
    
    for fixed_task in original_fixed:
        # Find matching entry in timetable
        found = False
        for entry in timetable:
            if (entry.start_time == fixed_task.start_time and
                entry.end_time == fixed_task.end_time and
                entry.title == fixed_task.title):
                found = True
                break
        
        if not found:
            missing_tasks.append(f"{fixed_task.start_time}-{fixed_task.end_time}: {fixed_task.title}")
    
    return len(missing_tasks) == 0, missing_tasks


def calculate_break_ratio(timetable: List[TimetableEntry]) -> float:
    """
    Calculate the ratio of break time to total scheduled time.
    
    Args:
        timetable: List of timetable entries
    
    Returns:
        float: Break ratio (0.0 to 1.0)
    
    Example:
        >>> ratio = calculate_break_ratio(timetable)
        >>> ratio >= 0.10  # At least 10% breaks
        True
    """
    total_time = 0
    break_time = 0
    
    for entry in timetable:
        start = time_to_minutes(entry.start_time)
        end = time_to_minutes(entry.end_time)
        duration = end - start
        
        total_time += duration
        
        if entry.type.value == "Break":
            break_time += duration
    
    if total_time == 0:
        return 0.0
    
    return break_time / total_time


def validate_chronological_order(timetable: List[TimetableEntry]) -> Tuple[bool, List[str]]:
    """
    Validate that timetable entries are in chronological order.
    
    Args:
        timetable: List of timetable entries
    
    Returns:
        Tuple of (is_ordered: bool, violations: List[str])
    
    Example:
        >>> ordered, violations = validate_chronological_order(timetable)
        >>> ordered
        True
    """
    violations = []
    
    for i in range(len(timetable) - 1):
        current_end = time_to_minutes(timetable[i].end_time)
        next_start = time_to_minutes(timetable[i+1].start_time)
        
        if current_end > next_start:
            violations.append(
                f"Entry {i} ends at {timetable[i].end_time} but entry {i+1} starts at {timetable[i+1].start_time}"
            )
    
    return len(violations) == 0, violations


def calculate_realism_score(timetable: List[TimetableEntry]) -> Dict[str, float]:
    """
    Calculate heuristic realism score for the timetable.
    
    Evaluates:
    - Break frequency (good: breaks every 60-90 min)
    - Task diversity (good: varied entry types)
    - Cognitive pacing (good: no consecutive high-intensity without breaks)
    - Duration appropriateness (good: sessions 30-120 min)
    
    Args:
        timetable: List of timetable entries
    
    Returns:
        Dict with individual scores and overall score (0.0-1.0)
    
    Example:
        >>> scores = calculate_realism_score(timetable)
        >>> scores['overall'] > 0.7  # Good realism
        True
    """
    if not timetable:
        return {'overall': 0.0, 'break_frequency': 0.0, 'diversity': 0.0, 'pacing': 0.0, 'duration': 0.0}
    
    # 1. Break frequency score
    work_blocks = [e for e in timetable if e.type.value not in ["Break", "Fixed"]]
    breaks = [e for e in timetable if e.type.value == "Break"]
    
    if work_blocks:
        break_frequency_score = min(1.0, len(breaks) / len(work_blocks))
    else:
        break_frequency_score = 0.0
    
    # 2. Task diversity score
    unique_types = len(set(e.type.value for e in timetable))
    diversity_score = min(1.0, unique_types / 4.0)  # Max 4 types
    
    # 3. Cognitive pacing score (no consecutive high-intensity)
    pacing_violations = 0
    for i in range(len(timetable) - 1):
        if (timetable[i].cognitive_intensity.value == "High" and
            timetable[i+1].cognitive_intensity.value == "High"):
            pacing_violations += 1
    
    pacing_score = max(0.0, 1.0 - (pacing_violations / max(1, len(timetable))))
    
    # 4. Duration appropriateness score
    appropriate_durations = 0
    for entry in timetable:
        start = time_to_minutes(entry.start_time)
        end = time_to_minutes(entry.end_time)
        duration = end - start
        
        # Appropriate: 10-120 min for work, 5-30 min for breaks
        if entry.type.value == "Break":
            if 5 <= duration <= 30:
                appropriate_durations += 1
        else:
            if 10 <= duration <= 120:
                appropriate_durations += 1
    
    duration_score = appropriate_durations / len(timetable) if timetable else 0.0
    
    # Overall score (weighted average)
    overall = (
        0.30 * break_frequency_score +
        0.20 * diversity_score +
        0.30 * pacing_score +
        0.20 * duration_score
    )
    
    return {
        'overall': round(overall, 2),
        'break_frequency': round(break_frequency_score, 2),
        'diversity': round(diversity_score, 2),
        'pacing': round(pacing_score, 2),
        'duration': round(duration_score, 2)
    }


def validate_schedule(
    timetable: List[TimetableEntry],
    fixed_tasks: List[RoutineTask] = None,
    free_slots: List[FreeSlot] = None
) -> Dict[str, any]:
    """
    Comprehensive schedule validation.
    
    Checks:
    - No time overlaps
    - Fixed tasks preserved
    - Chronological ordering
    - Adequate break ratio
    - Realism score
    
    Args:
        timetable: Generated timetable entries
        fixed_tasks: Original fixed tasks (optional)
        free_slots: Original free slots (optional)
    
    Returns:
        Dict with validation results and metrics
    
    Example:
        >>> results = validate_schedule(timetable, fixed_tasks, free_slots)
        >>> results['valid']
        True
        >>> results['break_ratio'] >= 0.10
        True
    """
    results = {
        'valid': True,
        'errors': [],
        'warnings': []
    }
    
    # Check overlaps
    overlaps = check_time_overlaps(timetable)
    if overlaps:
        results['valid'] = False
        results['errors'].append(f"Found {len(overlaps)} time overlaps")
        results['overlaps'] = overlaps
    
    # Check chronological order
    ordered, violations = validate_chronological_order(timetable)
    if not ordered:
        results['valid'] = False
        results['errors'].append(f"Chronological order violations: {len(violations)}")
        results['order_violations'] = violations
    
    # Check fixed tasks
    if fixed_tasks:
        preserved, missing = validate_fixed_tasks_preserved(fixed_tasks, timetable)
        if not preserved:
            results['valid'] = False
            results['errors'].append(f"Missing fixed tasks: {len(missing)}")
            results['missing_fixed'] = missing
    
    # Calculate break ratio
    break_ratio = calculate_break_ratio(timetable)
    results['break_ratio'] = round(break_ratio, 2)
    
    if break_ratio < 0.10:
        results['warnings'].append(f"Low break ratio: {break_ratio:.1%} (recommended: ≥10%)")
    
    # Calculate realism score
    realism = calculate_realism_score(timetable)
    results['realism_scores'] = realism
    
    if realism['overall'] < 0.6:
        results['warnings'].append(f"Low realism score: {realism['overall']} (recommended: ≥0.6)")
    
    # Summary stats
    results['total_entries'] = len(timetable)
    results['work_entries'] = len([e for e in timetable if e.type.value not in ["Break", "Fixed"]])
    results['break_entries'] = len([e for e in timetable if e.type.value == "Break"])
    results['fixed_entries'] = len([e for e in timetable if e.type.value == "Fixed"])
    
    return results
