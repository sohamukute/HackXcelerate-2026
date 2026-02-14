"""
NASA TLX-inspired fatigue engine for Cognitive-Aware Task Scheduler.

Mathematical model for estimating cognitive fatigue based on task characteristics.
No LLM involvement - pure deterministic calculations.

NASA TLX (Task Load Index) measures workload across six dimensions:
- Mental Demand
- Physical Demand
- Temporal Demand
- Performance
- Effort
- Frustration

Our simplified model focuses on cognitive aspects relevant to task scheduling.
"""

from ..schemas.output_schema import (
    StructuredTask,
    TLXAnalysis,
    EnergyState,
    TaskDifficulty
)


# TLX component weights (must sum to 1.0)
WEIGHT_MENTAL_DEMAND = 0.35      # Current task cognitive load
WEIGHT_EFFORT = 0.30             # Previous task cognitive load (effort carryover)
WEIGHT_TEMPORAL_DEMAND = 0.20    # Duration/urgency proxy from difficulty
WEIGHT_FRUSTRATION = 0.15        # Penalty for consecutive high-cognitive tasks


# Difficulty to temporal demand mapping
DIFFICULTY_TEMPORAL_MAP = {
    TaskDifficulty.HARD: 80,    # High temporal pressure
    TaskDifficulty.MEDIUM: 50,  # Moderate temporal pressure
    TaskDifficulty.LOW: 20      # Low temporal pressure
}


def calculate_mental_demand(current_task: StructuredTask) -> float:
    """
    Calculate mental demand component (0-100).
    
    Based on current task's cognitive load score.
    
    Args:
        current_task: The task to be scheduled
    
    Returns:
        float: Mental demand score (0-100)
    
    Example:
        >>> task = StructuredTask(cognitive_load_score=0.85, ...)
        >>> calculate_mental_demand(task)
        85.0
    """
    return current_task.cognitive_load_score * 100


def calculate_effort(previous_task: StructuredTask) -> float:
    """
    Calculate effort component (0-100).
    
    Based on previous task's cognitive load, representing carryover fatigue.
    
    Args:
        previous_task: The previously completed task
    
    Returns:
        float: Effort score (0-100)
    
    Example:
        >>> task = StructuredTask(cognitive_load_score=0.60, ...)
        >>> calculate_effort(task)
        60.0
    """
    return previous_task.cognitive_load_score * 100


def calculate_temporal_demand(current_task: StructuredTask) -> float:
    """
    Calculate temporal demand component (0-100).
    
    Based on task difficulty as a proxy for time pressure and urgency.
    Hard tasks typically have higher temporal demands.
    
    Args:
        current_task: The task to be scheduled
    
    Returns:
        float: Temporal demand score (0-100)
    
    Example:
        >>> task = StructuredTask(inferred_difficulty=TaskDifficulty.HARD, ...)
        >>> calculate_temporal_demand(task)
        80.0
    """
    return DIFFICULTY_TEMPORAL_MAP[current_task.inferred_difficulty]


def calculate_frustration(
    current_task: StructuredTask,
    previous_task: StructuredTask
) -> float:
    """
    Calculate frustration component (0-100).
    
    Penalty applied when both current and previous tasks have high cognitive load.
    This represents the frustration of consecutive demanding tasks without recovery.
    
    Args:
        current_task: The task to be scheduled
        previous_task: The previously completed task
    
    Returns:
        float: Frustration score (0-100)
    
    Logic:
        - Both tasks high cognitive (>0.6): 70 frustration
        - One task high cognitive: 40 frustration
        - Both tasks low cognitive: 10 frustration
    
    Example:
        >>> current = StructuredTask(cognitive_load_score=0.85, ...)
        >>> previous = StructuredTask(cognitive_load_score=0.75, ...)
        >>> calculate_frustration(current, previous)
        70.0
    """
    HIGH_COGNITIVE_THRESHOLD = 0.6
    
    current_high = current_task.cognitive_load_score > HIGH_COGNITIVE_THRESHOLD
    previous_high = previous_task.cognitive_load_score > HIGH_COGNITIVE_THRESHOLD
    
    if current_high and previous_high:
        return 70.0  # High frustration: back-to-back demanding tasks
    elif current_high or previous_high:
        return 40.0  # Moderate frustration: one demanding task
    else:
        return 10.0  # Low frustration: both tasks manageable


def calculate_fatigue_score(
    current_task: StructuredTask,
    previous_task: StructuredTask
) -> int:
    """
    Calculate overall fatigue score using NASA TLX-inspired formula.
    
    Formula:
        Fatigue = 0.35 × Mental Demand
                + 0.30 × Effort
                + 0.20 × Temporal Demand
                + 0.15 × Frustration
    
    Args:
        current_task: The task to be scheduled
        previous_task: The previously completed task
    
    Returns:
        int: Fatigue score (0-100)
            0-39: Low fatigue (High energy)
            40-69: Moderate fatigue (Medium energy)
            70-100: High fatigue (Low energy)
    
    Example:
        >>> current = StructuredTask(
        ...     cognitive_load_score=0.85,
        ...     inferred_difficulty=TaskDifficulty.HARD,
        ...     ...
        ... )
        >>> previous = StructuredTask(
        ...     cognitive_load_score=0.25,
        ...     inferred_difficulty=TaskDifficulty.LOW,
        ...     ...
        ... )
        >>> calculate_fatigue_score(current, previous)
        52
    """
    mental_demand = calculate_mental_demand(current_task)
    effort = calculate_effort(previous_task)
    temporal_demand = calculate_temporal_demand(current_task)
    frustration = calculate_frustration(current_task, previous_task)
    
    # Weighted sum
    fatigue = (
        WEIGHT_MENTAL_DEMAND * mental_demand +
        WEIGHT_EFFORT * effort +
        WEIGHT_TEMPORAL_DEMAND * temporal_demand +
        WEIGHT_FRUSTRATION * frustration
    )
    
    # Round to integer and clamp to [0, 100]
    return max(0, min(100, int(round(fatigue))))


def classify_energy_state(fatigue_score: int) -> EnergyState:
    """
    Classify energy state based on fatigue score.
    
    Mapping:
        0-39: High Energy (optimal for deep work)
        40-69: Medium Energy (focused work with breaks)
        70-100: Low Energy (light tasks, recovery needed)
    
    Args:
        fatigue_score: Fatigue score (0-100)
    
    Returns:
        EnergyState: Classified energy state
    
    Example:
        >>> classify_energy_state(25)
        <EnergyState.HIGH: 'High'>
        >>> classify_energy_state(55)
        <EnergyState.MEDIUM: 'Medium'>
        >>> classify_energy_state(85)
        <EnergyState.LOW: 'Low'>
    """
    if fatigue_score < 40:
        return EnergyState.HIGH
    elif fatigue_score < 70:
        return EnergyState.MEDIUM
    else:
        return EnergyState.LOW


def analyze_cognitive_state(
    current_task: StructuredTask,
    previous_task: StructuredTask
) -> TLXAnalysis:
    """
    Perform complete TLX analysis for task scheduling.
    
    This is the main entry point for the TLX engine. It calculates
    the fatigue score and classifies the energy state.
    
    Args:
        current_task: The task to be scheduled
        previous_task: The previously completed task
    
    Returns:
        TLXAnalysis: Complete analysis with fatigue score and energy state
    
    Example:
        >>> current = StructuredTask(...)
        >>> previous = StructuredTask(...)
        >>> analysis = analyze_cognitive_state(current, previous)
        >>> analysis.fatigue_score
        45
        >>> analysis.energy_state
        <EnergyState.MEDIUM: 'Medium'>
    """
    fatigue_score = calculate_fatigue_score(current_task, previous_task)
    energy_state = classify_energy_state(fatigue_score)
    
    return TLXAnalysis(
        fatigue_score=fatigue_score,
        energy_state=energy_state
    )
