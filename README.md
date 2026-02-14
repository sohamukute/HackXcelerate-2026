# Cognitive-Aware Task Scheduler

Production-ready backend for intelligent task scheduling using LangChain, NASA TLX fatigue modeling, and cognitive-aware algorithms.

## Features

- 🧠 **Natural Language Processing**: Single LLM call to structure tasks with cognitive metadata
- 📊 **NASA TLX Fatigue Engine**: Mathematical model for cognitive load assessment
- ⏰ **Smart Scheduling**: Full-day timetable generation based on energy states
- 🎯 **Cognitive Pacing**: Prevents burnout with intelligent break insertion
- 📝 **Strict Schema Validation**: Pydantic models ensure data integrity
- 🚀 **Hackathon Optimized**: Fast, explainable, and deterministic

## Installation

```bash
# Clone or navigate to project directory
cd scheduler

# Install dependencies
pip install -r requirements.txt

# Set OpenAI API key
export OPENAI_API_KEY="your-api-key-here"  # Linux/Mac
# OR
set OPENAI_API_KEY=your-api-key-here  # Windows CMD
# OR
$env:OPENAI_API_KEY="your-api-key-here"  # Windows PowerShell
```

## Quick Start

```python
from cognitive_scheduler import run_scheduler

# Define weekly routine
weekly_routine = {
    "monday": [
        {
            "start_time": "09:00",
            "end_time": "10:00",
            "title": "Team Meeting",
            "description": "Daily standup",
            "category": "Work",
            "type": "Fixed",
            "estimated_duration_minutes": 60
        }
    ],
    "tuesday": [],
    # ... other days
}

# Run scheduler
result = run_scheduler(
    current_task_text="Deep analysis of ML research papers",
    previous_task_text="Responded to emails",
    weekly_routine=weekly_routine,
    user_id="user_123"
)

# Access results
print(f"Energy State: {result['tlx_analysis']['energy_state']}")
print(f"Timetable Entries: {len(result['generated_timetable'])}")
```

## CLI Usage

```bash
# Run with example data
python -m cognitive_scheduler.pipeline.main_orchestrator
```

## Architecture

```
cognitive_scheduler/
├── pipeline/
│   └── main_orchestrator.py      # Main execution pipeline
├── llm/
│   └── task_structuring_chain.py # LangChain NLP (ONLY LLM call)
├── routine/
│   └── slot_generator.py         # Free slot calculation (rule-based)
├── tlx/
│   └── tlx_engine.py             # NASA TLX fatigue model (mathematical)
├── scheduler/
│   └── cognitive_scheduler.py    # Intelligent timetable generation
├── utils/
│   └── time_utils.py             # Time conversion utilities
└── schemas/
    └── output_schema.py          # Pydantic models
```

## Pipeline Flow

1. **Task Structuring** (LLM): Convert natural language → structured tasks
2. **Day Detection**: Auto-detect current weekday
3. **Slot Generation**: Calculate free time slots from routine
4. **TLX Analysis**: Compute fatigue score and energy state
5. **Cognitive Scheduling**: Generate full-day timetable
6. **Validation**: Ensure schema compliance

## Output Schema

```json
{
  "user_id": "string",
  "current_task": {
    "title": "string",
    "inferred_difficulty": "Hard | Medium | Low",
    "cognitive_load_score": 0.85
  },
  "tlx_analysis": {
    "fatigue_score": 35,
    "energy_state": "High"
  },
  "generated_timetable": [
    {
      "start_time": "09:00",
      "end_time": "10:30",
      "title": "Task Name",
      "type": "Deep Work",
      "cognitive_intensity": "High"
    }
  ]
}
```

## Scheduling Rules

- **High Energy + Hard Task**: 90-120 min deep work blocks
- **Medium Energy**: 60-90 min focused work with breaks
- **Low Energy**: 30-45 min light work with recovery
- **Auto-fill**: Remaining slots with light work and buffers

## Configuration

Edit constants in respective modules:

- `slot_generator.py`: Wake window (default: 06:00-23:00)
- `cognitive_scheduler.py`: Work durations and break times
- `tlx_engine.py`: TLX component weights

## Requirements

- Python 3.8+
- LangChain
- OpenAI API key
- Pydantic 2.0+

## License

MIT License - Built for PS-03 Hackathon
