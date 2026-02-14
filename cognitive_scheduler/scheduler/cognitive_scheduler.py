"""
Cognitive-aware scheduler for generating full-day timetables.

Implements intelligent scheduling rules based on cognitive state, task difficulty,
and available time slots. No LLM involvement - pure algorithmic scheduling.
"""

from typing import List, Tuple
from ..schemas.output_schema import (
    StructuredTask,
    FreeSlot,
    TLXAnalysis,
    TimetableEntry,
    TimetableEntryType,
    CognitiveIntensity,
    EnergyState,
    TaskDifficulty
)
from ..utils.time_utils import minutes_to_time
from ..routine.slot_generator import get_slot_duration


# ============================================================================
# SCHEDULING PARAMETERS
# ============================================================================

# Deep work durations (minutes)
DEEP_WORK_MIN = 90
DEEP_WORK_MAX = 120

# Focused work durations (minutes)
FOCUSED_WORK_MIN = 60
FOCUSED_WORK_MAX = 90

# Light work durations (minutes)
LIGHT_WORK_MIN = 30
LIGHT_WORK_MAX = 45

# Break durations (minutes)
RECOVERY_BREAK = 15
SHORT_BREAK = 10

# Minimum slot size to consider (minutes)
MIN_USABLE_SLOT = 20


# ============================================================================
# SCHEDULING LOGIC
# ============================================================================

def determine_work_duration(
    task_difficulty: TaskDifficulty,
    energy_state: EnergyState,
    available_duration: int
) -> int:
    """
    Determine optimal work duration based on task difficulty and energy state.
    
    Scheduling Rules:
        High Energy + Hard Task → 90-120 min (Deep Work)
        Medium Energy → 60-90 min (Focused Work)
        Low Energy → 30-45 min (Light Work)
    
    Args:
        task_difficulty: Difficulty level of the task
        energy_state: Current energy state from TLX analysis
        available_duration: Available time in the slot (minutes)
    
    Returns:
        int: Optimal work duration in minutes
    
    Example:
        >>> determine_work_duration(TaskDifficulty.HARD, EnergyState.HIGH, 150)
        120  # Full deep work session
        >>> determine_work_duration(TaskDifficulty.HARD, EnergyState.LOW, 150)
        45   # Shortened due to low energy
    """
    # High energy + Hard task = Deep work
    if energy_state == EnergyState.HIGH and task_difficulty == TaskDifficulty.HARD:
        target = min(DEEP_WORK_MAX, available_duration)
        return max(DEEP_WORK_MIN, target)
    
    # Medium energy = Focused work
    elif energy_state == EnergyState.MEDIUM:
        target = min(FOCUSED_WORK_MAX, available_duration)
        return max(FOCUSED_WORK_MIN, min(target, available_duration))
    
    # Low energy = Light work
    else:
        target = min(LIGHT_WORK_MAX, available_duration)
        return max(LIGHT_WORK_MIN, min(target, available_duration))


def determine_entry_type(
    task_difficulty: TaskDifficulty,
    energy_state: EnergyState
) -> TimetableEntryType:
    """
    Determine timetable entry type based on task and energy.
    
    Args:
        task_difficulty: Difficulty level of the task
        energy_state: Current energy state
    
    Returns:
        TimetableEntryType: Entry type classification
    
    Example:
        >>> determine_entry_type(TaskDifficulty.HARD, EnergyState.HIGH)
        <TimetableEntryType.DEEP_WORK: 'Deep Work'>
    """
    if energy_state == EnergyState.HIGH and task_difficulty == TaskDifficulty.HARD:
        return TimetableEntryType.DEEP_WORK
    elif energy_state == EnergyState.LOW:
        return TimetableEntryType.LIGHT_WORK
    else:
        return TimetableEntryType.DEEP_WORK if task_difficulty == TaskDifficulty.HARD else TimetableEntryType.LIGHT_WORK


def determine_cognitive_intensity(
    task_difficulty: TaskDifficulty,
    energy_state: EnergyState
) -> CognitiveIntensity:
    """
    Determine cognitive intensity for scheduled task.
    
    Args:
        task_difficulty: Difficulty level of the task
        energy_state: Current energy state
    
    Returns:
        CognitiveIntensity: Intensity classification
    
    Example:
        >>> determine_cognitive_intensity(TaskDifficulty.HARD, EnergyState.HIGH)
        <CognitiveIntensity.HIGH: 'High'>
    """
    if task_difficulty == TaskDifficulty.HARD and energy_state != EnergyState.LOW:
        return CognitiveIntensity.HIGH
    elif task_difficulty == TaskDifficulty.LOW or energy_state == EnergyState.LOW:
        return CognitiveIntensity.LOW
    else:
        return CognitiveIntensity.MEDIUM


def schedule_primary_task(
    task: StructuredTask,
    free_slots: List[FreeSlot],
    energy_state: EnergyState
) -> Tuple[List[TimetableEntry], List[FreeSlot]]:
    """
    Schedule the primary task in the best available slot.
    
    ENHANCED Strategy:
        1. Find longest available slot
        2. Determine optimal work duration based on energy and difficulty
        3. For LOW energy: Split into multiple short work + break cycles
        4. For MEDIUM/HIGH energy: Single work block + recovery break
        5. Return remaining slots
    
    Args:
        task: The task to schedule
        free_slots: Available time slots
        energy_state: Current energy state
    
    Returns:
        Tuple of (scheduled_entries, remaining_slots)
    
    Example:
        >>> task = StructuredTask(title="Research", inferred_difficulty=TaskDifficulty.HARD, ...)
        >>> slots = [FreeSlot(start_minutes=540, end_minutes=720, ...)]  # 09:00-12:00
        >>> entries, remaining = schedule_primary_task(task, slots, EnergyState.HIGH)
        >>> len(entries)
        2  # Task + break
    """
    if not free_slots:
        return [], []
    
    # Find longest slot
    longest_slot = max(free_slots, key=get_slot_duration)
    available_duration = get_slot_duration(longest_slot)
    
    entries = []
    task_start = longest_slot.start_minutes
    current_time = task_start
    
    # LOW ENERGY: Multiple short work-break cycles for cognitive pacing
    if energy_state == EnergyState.LOW:
        # Work in 30-40 min chunks with 10-15 min breaks
        work_chunk = 35  # minutes
        break_chunk = 12  # minutes
        
        remaining_in_slot = available_duration
        cycles = 0
        max_cycles = 3  # Limit to prevent over-scheduling
        
        while remaining_in_slot >= work_chunk + break_chunk and cycles < max_cycles:
            # Work block
            entries.append(
                TimetableEntry(
                    start_time=minutes_to_time(current_time),
                    end_time=minutes_to_time(current_time + work_chunk),
                    title=task.title if cycles == 0 else f"{task.title} - Continuation",
                    type=TimetableEntryType.LIGHT_WORK,
                    cognitive_intensity=CognitiveIntensity.LOW
                )
            )
            current_time += work_chunk
            
            # Break
            entries.append(
                TimetableEntry(
                    start_time=minutes_to_time(current_time),
                    end_time=minutes_to_time(current_time + break_chunk),
                    title="Recovery Break",
                    type=TimetableEntryType.BREAK,
                    cognitive_intensity=CognitiveIntensity.LOW
                )
            )
            current_time += break_chunk
            remaining_in_slot -= (work_chunk + break_chunk)
            cycles += 1
        
        task_end = current_time
    
    # MEDIUM/HIGH ENERGY: Standard work block + break
    else:
        # Determine work duration
        work_duration = determine_work_duration(
            task.inferred_difficulty,
            energy_state,
            available_duration
        )
        
        # Create task entry
        task_end = task_start + work_duration
        
        entries.append(
            TimetableEntry(
                start_time=minutes_to_time(task_start),
                end_time=minutes_to_time(task_end),
                title=task.title,
                type=determine_entry_type(task.inferred_difficulty, energy_state),
                cognitive_intensity=determine_cognitive_intensity(task.inferred_difficulty, energy_state)
            )
        )
        
        # Add recovery break after work
        break_duration = RECOVERY_BREAK if energy_state == EnergyState.HIGH else SHORT_BREAK
        
        if task_end + break_duration <= longest_slot.end_minutes:
            entries.append(
                TimetableEntry(
                    start_time=minutes_to_time(task_end),
                    end_time=minutes_to_time(task_end + break_duration),
                    title="Recovery Break",
                    type=TimetableEntryType.BREAK,
                    cognitive_intensity=CognitiveIntensity.LOW
                )
            )
            task_end += break_duration
    
    # Calculate remaining slots
    remaining_slots = []
    
    # Add remaining time in current slot
    if task_end + MIN_USABLE_SLOT <= longest_slot.end_minutes:
        remaining_slots.append(
            FreeSlot(
                start_time=minutes_to_time(task_end),
                end_time=longest_slot.end_time,
                start_minutes=task_end,
                end_minutes=longest_slot.end_minutes
            )
        )
    
    # Add other slots
    for slot in free_slots:
        if slot != longest_slot:
            remaining_slots.append(slot)
    
    return entries, remaining_slots


def fill_remaining_slots(
    remaining_slots: List[FreeSlot],
    primary_task_title: str,
    energy_state: EnergyState = EnergyState.MEDIUM
) -> List[TimetableEntry]:
    """
    Fill remaining free slots with diversified, cognitively-aware activities.
    
    ENHANCED Strategy (Cognitive Diversification):
        - Slots > 90 min: Split into work + break + review
        - Slots 60-90 min: Review & planning (low intensity)
        - Slots 30-60 min: Task continuation or preparation
        - Slots 20-30 min: Administrative buffer
        - Slots < 20 min: Recovery break
    
    Provides realistic variety:
        - Preparation blocks (before main work)
        - Review blocks (after main work)
        - Administrative time (realistic overhead)
        - Buffer time (transitions)
    
    Args:
        remaining_slots: Slots not used by primary task
        primary_task_title: Title of primary task (for related activities)
        energy_state: Current energy state (affects intensity)
    
    Returns:
        List of TimetableEntry objects with diversified activities
    
    Example:
        >>> slots = [FreeSlot(start_minutes=900, end_minutes=1020, ...)]  # 15:00-17:00 (120 min)
        >>> entries = fill_remaining_slots(slots, "Research Paper Analysis", EnergyState.MEDIUM)
        >>> len(entries)
        3  # Work continuation + break + review
    """
    entries = []
    
    # Activity templates for diversification
    activity_types = [
        ("Review & Planning", "reviewing notes and planning next steps"),
        ("Preparation", "gathering materials and preparing workspace"),
        ("Continuation", "continuing work on"),
        ("Administrative Tasks", "handling administrative overhead"),
    ]
    
    activity_index = 0  # Rotate through activities for variety
    
    for slot in remaining_slots:
        duration = get_slot_duration(slot)
        slot_start = slot.start_minutes
        
        if duration >= 90:
            # Long slot: Split into multiple activities for cognitive pacing
            # Pattern: Light work (45 min) + Break (10 min) + Review (35 min)
            
            # First segment: Light continuation work
            entries.append(
                TimetableEntry(
                    start_time=minutes_to_time(slot_start),
                    end_time=minutes_to_time(slot_start + 45),
                    title=f"{primary_task_title} - Continuation",
                    type=TimetableEntryType.LIGHT_WORK,
                    cognitive_intensity=CognitiveIntensity.MEDIUM if energy_state != EnergyState.LOW else CognitiveIntensity.LOW
                )
            )
            
            # Break
            entries.append(
                TimetableEntry(
                    start_time=minutes_to_time(slot_start + 45),
                    end_time=minutes_to_time(slot_start + 55),
                    title="Recovery Break",
                    type=TimetableEntryType.BREAK,
                    cognitive_intensity=CognitiveIntensity.LOW
                )
            )
            
            # Review/Planning
            remaining_time = duration - 55
            entries.append(
                TimetableEntry(
                    start_time=minutes_to_time(slot_start + 55),
                    end_time=slot.end_time,
                    title=f"{primary_task_title} - Review & Planning",
                    type=TimetableEntryType.LIGHT_WORK,
                    cognitive_intensity=CognitiveIntensity.LOW
                )
            )
        
        elif duration >= 60:
            # Medium-long slot: Review & Planning (low cognitive load)
            entries.append(
                TimetableEntry(
                    start_time=slot.start_time,
                    end_time=slot.end_time,
                    title=f"{primary_task_title} - Review & Planning",
                    type=TimetableEntryType.LIGHT_WORK,
                    cognitive_intensity=CognitiveIntensity.LOW
                )
            )
        
        elif duration >= 30:
            # Medium slot: Rotate through activity types for variety
            activity_name, activity_desc = activity_types[activity_index % len(activity_types)]
            activity_index += 1
            
            entries.append(
                TimetableEntry(
                    start_time=slot.start_time,
                    end_time=slot.end_time,
                    title=f"{primary_task_title} - {activity_name}",
                    type=TimetableEntryType.LIGHT_WORK,
                    cognitive_intensity=CognitiveIntensity.MEDIUM if energy_state == EnergyState.HIGH else CognitiveIntensity.LOW
                )
            )
        
        elif duration >= 20:
            # Short slot: Administrative buffer
            entries.append(
                TimetableEntry(
                    start_time=slot.start_time,
                    end_time=slot.end_time,
                    title="Administrative Buffer",
                    type=TimetableEntryType.LIGHT_WORK,
                    cognitive_intensity=CognitiveIntensity.LOW
                )
            )
        
        else:
            # Very short slot: Recovery break
            entries.append(
                TimetableEntry(
                    start_time=slot.start_time,
                    end_time=slot.end_time,
                    title="Buffer Time",
                    type=TimetableEntryType.BREAK,
                    cognitive_intensity=CognitiveIntensity.LOW
                )
            )
    
    return entries


def generate_timetable(
    current_task: StructuredTask,
    free_slots: List[FreeSlot],
    tlx_analysis: TLXAnalysis,
    fixed_tasks: List = None
) -> List[TimetableEntry]:
    """
    Generate complete day timetable with cognitive-aware scheduling.
    
    This is the main entry point for the scheduler. It implements the
    full scheduling algorithm with cognitive pacing and includes fixed
    routine tasks in the final output.
    
    Algorithm:
        1. Convert fixed tasks to timetable entries
        2. Schedule primary task in longest slot based on energy state
        3. Add recovery breaks after deep work
        4. Fill remaining slots with light work and buffers
        5. Merge all entries and sort by start time
    
    Args:
        current_task: The main task to schedule
        free_slots: Available time slots
        tlx_analysis: TLX fatigue analysis result
        fixed_tasks: Optional list of fixed routine tasks (RoutineTask objects)
    
    Returns:
        List of TimetableEntry objects representing complete day schedule
    
    Example:
        >>> task = StructuredTask(...)
        >>> slots = [FreeSlot(...), FreeSlot(...)]
        >>> analysis = TLXAnalysis(fatigue_score=35, energy_state=EnergyState.HIGH)
        >>> fixed = [RoutineTask(...)]
        >>> timetable = generate_timetable(task, slots, analysis, fixed)
        >>> len(timetable)
        8  # Fixed tasks + primary task + break + light work slots
    """
    all_entries = []
    
    # Convert fixed tasks to timetable entries
    if fixed_tasks:
        for fixed_task in fixed_tasks:
            all_entries.append(
                TimetableEntry(
                    start_time=fixed_task.start_time,
                    end_time=fixed_task.end_time,
                    title=fixed_task.title,
                    type=TimetableEntryType.FIXED,
                    cognitive_intensity=CognitiveIntensity.MEDIUM  # Default for fixed tasks
                )
            )
    
    # Schedule flexible tasks only if there are free slots
    if free_slots:
        # Schedule primary task
        primary_entries, remaining_slots = schedule_primary_task(
            current_task,
            free_slots,
            tlx_analysis.energy_state
        )
        
        # Fill remaining slots with diversified activities
        filler_entries = fill_remaining_slots(
            remaining_slots,
            current_task.title,
            tlx_analysis.energy_state  # Pass energy state for adaptive intensity
        )
        
        # Add flexible task entries
        all_entries.extend(primary_entries)
        all_entries.extend(filler_entries)
    
    # Sort by start time for chronological order
    all_entries.sort(key=lambda e: e.start_time)
    
    return all_entries
