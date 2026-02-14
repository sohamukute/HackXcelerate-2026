"""
Free slot generator for Cognitive-Aware Task Scheduler.

Rule-based calculation of available time slots from weekly routine.
No LLM involvement - pure algorithmic approach.
"""

from typing import List, Tuple
from ..schemas.output_schema import RoutineTask, FreeSlot
from ..utils.time_utils import (
    time_to_minutes,
    minutes_to_time,
    merge_intervals,
    get_current_weekday
)


# Default wake window (06:00 - 23:00)
DEFAULT_WAKE_START = 6 * 60  # 06:00 in minutes
DEFAULT_WAKE_END = 23 * 60   # 23:00 in minutes

# Minimum slot duration in minutes
MIN_SLOT_DURATION = 15


def extract_busy_intervals(routine_tasks: List[RoutineTask]) -> List[Tuple[int, int]]:
    """
    Extract busy time intervals from routine tasks.
    
    Args:
        routine_tasks: List of fixed routine tasks for the day
    
    Returns:
        List of (start_minutes, end_minutes) tuples representing busy periods
    
    Example:
        >>> tasks = [
        ...     RoutineTask(start_time="09:00", end_time="10:00", ...),
        ...     RoutineTask(start_time="14:00", end_time="15:30", ...)
        ... ]
        >>> extract_busy_intervals(tasks)
        [(540, 600), (840, 930)]
    """
    intervals = []
    for task in routine_tasks:
        start_mins = time_to_minutes(task.start_time)
        end_mins = time_to_minutes(task.end_time)
        intervals.append((start_mins, end_mins))
    return intervals


def calculate_free_slots(
    busy_intervals: List[Tuple[int, int]],
    wake_start: int = DEFAULT_WAKE_START,
    wake_end: int = DEFAULT_WAKE_END,
    min_duration: int = MIN_SLOT_DURATION
) -> List[FreeSlot]:
    """
    Calculate free time slots from busy intervals within wake window.
    
    Algorithm:
        1. Merge overlapping busy intervals
        2. Find gaps between merged intervals
        3. Filter slots by minimum duration
        4. Convert to FreeSlot objects
    
    Args:
        busy_intervals: List of (start_minutes, end_minutes) tuples
        wake_start: Wake window start in minutes (default: 06:00)
        wake_end: Wake window end in minutes (default: 23:00)
        min_duration: Minimum slot duration in minutes (default: 15)
    
    Returns:
        List of FreeSlot objects representing available time
    
    Example:
        >>> busy = [(540, 600), (840, 930)]  # 09:00-10:00, 14:00-15:30
        >>> slots = calculate_free_slots(busy)
        >>> len(slots)
        3  # 06:00-09:00, 10:00-14:00, 15:30-23:00
    """
    free_slots = []
    
    # If no busy intervals, entire wake window is free
    if not busy_intervals:
        return [
            FreeSlot(
                start_time=minutes_to_time(wake_start),
                end_time=minutes_to_time(wake_end),
                start_minutes=wake_start,
                end_minutes=wake_end
            )
        ]
    
    # Merge overlapping/adjacent busy intervals
    merged_busy = merge_intervals(busy_intervals)
    
    # Calculate free slots
    current_time = wake_start
    
    for busy_start, busy_end in merged_busy:
        # Free slot before this busy period
        if current_time < busy_start:
            duration = busy_start - current_time
            if duration >= min_duration:
                free_slots.append(
                    FreeSlot(
                        start_time=minutes_to_time(current_time),
                        end_time=minutes_to_time(busy_start),
                        start_minutes=current_time,
                        end_minutes=busy_start
                    )
                )
        
        # Move current time to end of busy period
        current_time = max(current_time, busy_end)
    
    # Free slot after last busy period
    if current_time < wake_end:
        duration = wake_end - current_time
        if duration >= min_duration:
            free_slots.append(
                FreeSlot(
                    start_time=minutes_to_time(current_time),
                    end_time=minutes_to_time(wake_end),
                    start_minutes=current_time,
                    end_minutes=wake_end
                )
            )
    
    return free_slots


def generate_free_slots_for_day(
    weekly_routine: dict,
    target_day: str = None
) -> List[FreeSlot]:
    """
    Generate free slots for a specific day from weekly routine.
    
    This is the main entry point for slot generation. It automatically
    detects the current day if not specified and processes the routine.
    
    Args:
        weekly_routine: Dictionary with day names as keys and RoutineTask lists as values
        target_day: Specific day to process (default: current day)
    
    Returns:
        List of FreeSlot objects for the specified day
    
    Example:
        >>> routine = {
        ...     "monday": [RoutineTask(...)],
        ...     "tuesday": [],
        ...     ...
        ... }
        >>> slots = generate_free_slots_for_day(routine, "monday")
    """
    # Auto-detect current day if not specified
    if target_day is None:
        target_day = get_current_weekday()
    
    # Get routine tasks for target day
    routine_tasks = weekly_routine.get(target_day, [])
    
    # Extract busy intervals
    busy_intervals = extract_busy_intervals(routine_tasks)
    
    # Calculate and return free slots
    return calculate_free_slots(busy_intervals)


def get_slot_duration(slot: FreeSlot) -> int:
    """
    Get duration of a free slot in minutes.
    
    Args:
        slot: FreeSlot object
    
    Returns:
        int: Duration in minutes
    
    Example:
        >>> slot = FreeSlot(start_time="09:00", end_time="10:30", ...)
        >>> get_slot_duration(slot)
        90
    """
    return slot.end_minutes - slot.start_minutes


def find_longest_slot(slots: List[FreeSlot]) -> FreeSlot:
    """
    Find the longest free slot from a list.
    
    Args:
        slots: List of FreeSlot objects
    
    Returns:
        FreeSlot: The longest slot (or first if multiple have same duration)
    
    Raises:
        ValueError: If slots list is empty
    
    Example:
        >>> slots = [slot1, slot2, slot3]  # Various durations
        >>> longest = find_longest_slot(slots)
    """
    if not slots:
        raise ValueError("Cannot find longest slot from empty list")
    
    return max(slots, key=get_slot_duration)
