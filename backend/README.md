# Cognitive Scheduler - Backend README

## Quick Start

### 1. Install Dependencies
```bash
cd backend
pip install -r requirements.txt
```

### 2. Set Environment Variables
Copy `.env.example` to `.env` and add your API keys:
```bash
cp .env.example .env
```

Edit `.env`:
```
GOOGLE_API_KEY=your-gemini-key-here
# OR
OPENAI_API_KEY=your-openai-key-here
```

### 3. Run the Server
```bash
# From the backend directory
python -m uvicorn app.main:app --reload

# Or from the scheduler root directory
cd backend
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 4. Access the Application
- **Frontend**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/api/health

## API Endpoints

### Schedule Generation
```bash
POST /api/schedules/generate
```

Example request:
```json
{
  "current_task_text": "Solve graph theory problems",
  "previous_task_text": "Studied for 3 hours",
  "use_gemini": false,
  "weekly_routine": {
    "monday": [],
    "tuesday": [],
    ...
  }
}
```

### Get Schedule History
```bash
GET /api/schedules/
```

### Get Specific Schedule
```bash
GET /api/schedules/{schedule_id}
```

### Delete Schedule
```bash
DELETE /api/schedules/{schedule_id}
```

## Database

The backend uses SQLite by default for development. The database file is created automatically at `cognitive_scheduler.db`.

### Models:
- **User**: User accounts
- **WeeklyRoutine**: User's weekly fixed tasks
- **ScheduleHistory**: Generated schedules

## Features

✅ FastAPI backend with automatic API documentation
✅ SQLAlchemy database integration
✅ Pydantic schema validation
✅ CORS enabled for frontend
✅ Beautiful dark-themed UI
✅ Real-time schedule generation
✅ Cognitive analysis visualization
✅ Schedule history tracking

## Architecture

```
backend/
├── app/
│   ├── main.py              # FastAPI application
│   ├── config.py            # Configuration
│   ├── database.py          # Database setup
│   ├── models/              # SQLAlchemy models
│   ├── schemas/             # Pydantic schemas
│   ├── api/                 # API endpoints
│   └── services/            # Business logic
└── frontend/                # Static frontend files
```
