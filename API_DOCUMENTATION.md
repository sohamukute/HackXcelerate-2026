# Cognitive-Aware Task Scheduler - API Documentation

## Quick Start

```python
from cognitive_scheduler import run_scheduler

result = run_scheduler(
    current_task_text="Your current task description",
    previous_task_text="Your previous task description",
    weekly_routine={...},  # See schema below
    user_id="user_123"
)
```

## API Reference

### Main Function

#### `run_scheduler()`

Execute the complete cognitive-aware scheduling pipeline.

**Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `current_task_text` | `str` | Yes | Natural language description of current task |
| `previous_task_text` | `str` | Yes | Natural language description of previous task |
| `weekly_routine` | `dict` | Yes | Weekly schedule (see schema below) |
| `user_id` | `str` | No | User identifier (default: "default_user") |
| `api_key` | `str` | No | OpenAI API key (uses `OPENAI_API_KEY` env var if not provided) |

**Returns:** `dict` - Complete scheduler output (see output schema)

**Raises:** `ValueError` - If inputs are invalid or pipeline fails

## Input Schema

### Weekly Routine Structure

```json
{
  "monday": [
    {
      "start_time": "HH:MM",
      "end_time": "HH:MM",
      "title": "string",
      "description": "string",
      "category": "Physical | Academic | Work | Personal",
      "type": "Fixed",
      "estimated_duration_minutes": int
    }
  ],
  "tuesday": [],
  "wednesday": [],
  "thursday": [],
  "friday": [],
  "saturday": [],
  "sunday": []
}
```

**Field Descriptions:**

- `start_time`: Start time in 24-hour format (e.g., "09:00")
- `end_time`: End time in 24-hour format (e.g., "10:30")
- `title`: Task title (required, non-empty)
- `description`: Detailed task description
- `category`: One of: Physical, Academic, Work, Personal
- `type`: Always "Fixed" for routine tasks
- `estimated_duration_minutes`: Duration in minutes (must be > 0)

## Output Schema

### Complete Output Structure

```json
{
  "user_id": "string",
  "current_task": {
    "title": "string",
    "description": "string",
    "category": "Academic | Work | Physical | Personal",
    "type": "Flexible",
    "inferred_difficulty": "Hard | Medium | Low",
    "cognitive_load_score": 0.85
  },
  "previous_task": {
    "title": "string",
    "description": "string",
    "category": "Academic | Work | Physical | Personal",
    "type": "Flexible",
    "inferred_difficulty": "Hard | Medium | Low",
    "cognitive_load_score": 0.25
  },
  "tlx_analysis": {
    "fatigue_score": 52,
    "energy_state": "High | Medium | Low"
  },
  "free_slots": [
    {
      "start_time": "HH:MM",
      "end_time": "HH:MM",
      "start_minutes": int,
      "end_minutes": int
    }
  ],
  "generated_timetable": [
    {
      "start_time": "HH:MM",
      "end_time": "HH:MM",
      "title": "string",
      "type": "Deep Work | Light Work | Break | Fixed",
      "cognitive_intensity": "High | Medium | Low"
    }
  ],
  "created_at": "ISO8601 datetime"
}
```

### Field Descriptions

#### `current_task` / `previous_task`

- `title`: Auto-generated concise task name
- `description`: Detailed task explanation
- `category`: Inferred category
- `type`: Always "Flexible" for user tasks
- `inferred_difficulty`: Auto-inferred from task description
- `cognitive_load_score`: 0.0 (minimal) to 1.0 (maximum mental effort)

#### `tlx_analysis`

- `fatigue_score`: 0-100 (NASA TLX-inspired calculation)
  - 0-39: Low fatigue (High energy)
  - 40-69: Moderate fatigue (Medium energy)
  - 70-100: High fatigue (Low energy)
- `energy_state`: "High" | "Medium" | "Low"

#### `free_slots`

- `start_time` / `end_time`: Time in HH:MM format
- `start_minutes` / `end_minutes`: Minutes since midnight (0-1440)

#### `generated_timetable`

- `start_time` / `end_time`: Scheduled time slot
- `title`: Task or activity name
- `type`: Entry type
  - "Deep Work": 90-120 min focused sessions
  - "Light Work": 30-60 min lighter tasks
  - "Break": Recovery periods
  - "Fixed": From weekly routine
- `cognitive_intensity`: "High" | "Medium" | "Low"

## Usage Examples

### Example 1: Basic Usage

```python
from cognitive_scheduler import run_scheduler

weekly_routine = {
    "monday": [
        {
            "start_time": "09:00",
            "end_time": "10:00",
            "title": "Team Standup",
            "description": "Daily team meeting",
            "category": "Work",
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
}

result = run_scheduler(
    current_task_text="Write comprehensive documentation for the API",
    previous_task_text="Fixed bugs in the authentication module",
    weekly_routine=weekly_routine,
    user_id="dev_user"
)

print(f"Energy State: {result['tlx_analysis']['energy_state']}")
print(f"Timetable Entries: {len(result['generated_timetable'])}")
```

### Example 2: With Custom API Key

```python
result = run_scheduler(
    current_task_text="Deep learning model training",
    previous_task_text="Data preprocessing",
    weekly_routine=routine,
    user_id="ml_engineer",
    api_key="sk-..."  # Custom API key
)
```

### Example 3: Accessing Results

```python
result = run_scheduler(...)

# Access TLX analysis
fatigue = result['tlx_analysis']['fatigue_score']
energy = result['tlx_analysis']['energy_state']

# Access timetable
for entry in result['generated_timetable']:
    print(f"{entry['start_time']}-{entry['end_time']}: {entry['title']}")
    print(f"  Type: {entry['type']}, Intensity: {entry['cognitive_intensity']}")

# Access free slots
for slot in result['free_slots']:
    duration = slot['end_minutes'] - slot['start_minutes']
    print(f"{slot['start_time']}-{slot['end_time']} ({duration} min)")
```

## Error Handling

### Common Errors

**Empty Task Text:**
```python
ValueError: current_task_text cannot be empty
```

**Invalid Routine Format:**
```python
ValueError: Invalid weekly_routine format: Missing required day: monday
```

**Missing API Key:**
```python
ValueError: OpenAI API key not found. Set OPENAI_API_KEY environment variable
```

**Invalid Time Format:**
```python
ValueError: end_time must be after start_time
```

### Error Handling Example

```python
try:
    result = run_scheduler(
        current_task_text="Task description",
        previous_task_text="Previous task",
        weekly_routine=routine
    )
except ValueError as e:
    print(f"Validation error: {e}")
except Exception as e:
    print(f"Unexpected error: {e}")
```

## Configuration

### Environment Variables

```bash
# Required for LLM task structuring
export OPENAI_API_KEY="your-api-key-here"

# Optional: Change default model
export OPENAI_MODEL="gpt-4o-mini"
```

### Module-Level Configuration

Edit constants in respective modules:

**Wake Window** (`routine/slot_generator.py`):
```python
DEFAULT_WAKE_START = 6 * 60   # 06:00
DEFAULT_WAKE_END = 23 * 60    # 23:00
```

**Work Durations** (`scheduler/cognitive_scheduler.py`):
```python
DEEP_WORK_MIN = 90    # minutes
DEEP_WORK_MAX = 120
FOCUSED_WORK_MIN = 60
FOCUSED_WORK_MAX = 90
```

**TLX Weights** (`tlx/tlx_engine.py`):
```python
WEIGHT_MENTAL_DEMAND = 0.35
WEIGHT_EFFORT = 0.30
WEIGHT_TEMPORAL_DEMAND = 0.20
WEIGHT_FRUSTRATION = 0.15
```

## Performance

- **LLM Call**: ~2-3 seconds (gpt-4o-mini)
- **Scheduling Logic**: <100ms (deterministic)
- **Total Pipeline**: ~3-4 seconds

## Limitations

1. **Single Day**: Currently generates timetable for current day only
2. **No Task Dependencies**: Tasks are scheduled independently
3. **Fixed Wake Window**: Default 06:00-23:00 (configurable)
4. **Single LLM Call**: Both tasks processed together (efficiency vs. flexibility trade-off)

## Best Practices

1. **Descriptive Task Text**: Provide detailed descriptions for better difficulty inference
2. **Complete Routine**: Fill in all weekdays (use empty arrays for free days)
3. **Realistic Durations**: Ensure routine task durations match actual time
4. **API Key Security**: Use environment variables, never hardcode
5. **Error Handling**: Always wrap calls in try-except blocks

## Support

For issues or questions:
- Check unit tests: `python test_units.py`
- Review walkthrough: See `walkthrough.md`
- Validate schemas: All models use Pydantic validation
