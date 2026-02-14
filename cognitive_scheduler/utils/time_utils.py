"""
Time utilities for Cognitive-Aware Task Scheduler.

Pure Python utilities for time conversion, day detection, and interval operations.
No LLM involvement - all deterministic calculations.
"""

from datetime import datetime
from typing import List, Tuple


def get_current_weekday() -> str:
    """
    Get current weekday name in lowercase.
    
    Returns:
        str: Weekday name (e.g., "monday", "tuesday", etc.)
    
    Example:
        >>> get_current_weekday()
        'friday'
    """
    weekdays = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
    return weekdays[datetime.now().weekday()]


def time_to_minutes(time_str: str) -> int:
    """
    Convert time string in HH:MM format to minutes since midnight.
    
    Args:
        time_str: Time in "HH:MM" format (e.g., "09:30")
    
    Returns:
        int: Minutes since midnight (0-1439)
    
    Example:
        >>> time_to_minutes("09:30")
        570
        >>> time_to_minutes("00:00")
        0
        >>> time_to_minutes("23:59")
        1439
    """
    hours, minutes = map(int, time_str.split(':'))
    return hours * 60 + minutes


def minutes_to_time(minutes: int) -> str:
    """
    Convert minutes since midnight to time string in HH:MM format.
    
    Args:
        minutes: Minutes since midnight (0-1440)
    
    Returns:
        str: Time in "HH:MM" format
    
    Example:
        >>> minutes_to_time(570)
        '09:30'
        >>> minutes_to_time(0)
        '00:00'
        >>> minutes_to_time(1439)
        '23:59'
    """
    hours = minutes // 60
    mins = minutes % 60
    return f"{hours:02d}:{mins:02d}"


def merge_intervals(intervals: List[Tuple[int, int]]) -> List[Tuple[int, int]]:
    """
    Merge overlapping or adjacent time intervals.
    
    This function takes a list of time intervals (as minute ranges) and merges
    any that overlap or are adjacent, returning a consolidated list.
    
    Args:
        intervals: List of (start_minutes, end_minutes) tuples
    
    Returns:
        List of merged (start_minutes, end_minutes) tuples, sorted by start time
    
    Example:
        >>> merge_intervals([(60, 120), (90, 150), (200, 250)])
        [(60, 150), (200, 250)]
        >>> merge_intervals([(60, 120), (120, 180)])  # Adjacent intervals
        [(60, 180)]
        >>> merge_intervals([])
        []
    
    Algorithm:
        1. Sort intervals by start time
        2. Iterate through sorted intervals
        3. If current overlaps/touches previous, merge them
        4. Otherwise, add as new interval
    """
    if not intervals:
        return []
    
    # Sort by start time
    sorted_intervals = sorted(intervals, key=lambda x: x[0])
    
    merged = [sorted_intervals[0]]
    
    for current_start, current_end in sorted_intervals[1:]:
        last_start, last_end = merged[-1]
        
        # Check if current interval overlaps or is adjacent to last merged interval
        if current_start <= last_end:
            # Merge by extending the end time
            merged[-1] = (last_start, max(last_end, current_end))
        else:
            # No overlap, add as new interval
            merged.append((current_start, current_end))
    
    return merged


def get_current_iso_datetime() -> str:
    """
    Get current datetime in ISO 8601 format with timezone.
    
    Returns:
        str: ISO formatted datetime string
    
    Example:
        >>> get_current_iso_datetime()
        '2026-02-14T16:03:48+05:30'
    """
    return datetime.now().astimezone().isoformat()


def calculate_duration_minutes(start_time: str, end_time: str) -> int:
    """
    Calculate duration in minutes between two time strings.
    
    Args:
        start_time: Start time in "HH:MM" format
        end_time: End time in "HH:MM" format
    
    Returns:
        int: Duration in minutes
    
    Example:
        >>> calculate_duration_minutes("09:00", "10:30")
        90
        >>> calculate_duration_minutes("23:00", "23:59")
        59
    """
    start_mins = time_to_minutes(start_time)
    end_mins = time_to_minutes(end_time)
    return end_mins - start_mins


def is_time_in_range(time_str: str, start_str: str, end_str: str) -> bool:
    """
    Check if a time falls within a given range.
    
    Args:
        time_str: Time to check in "HH:MM" format
        start_str: Range start in "HH:MM" format
        end_str: Range end in "HH:MM" format
    
    Returns:
        bool: True if time is within range (inclusive)
    
    Example:
        >>> is_time_in_range("10:00", "09:00", "11:00")
        True
        >>> is_time_in_range("08:00", "09:00", "11:00")
        False
    """
    time_mins = time_to_minutes(time_str)
    start_mins = time_to_minutes(start_str)
    end_mins = time_to_minutes(end_str)
    return start_mins <= time_mins <= end_mins
