@echo off
echo ========================================
echo Cognitive Scheduler - Starting Server
echo ========================================
echo.

cd backend

echo Setting environment variables...
set GOOGLE_API_KEY=AIzaSyDbE_C2qKtvwsLNHS7N6ENXqDTuzsPJYqE

echo.
echo Starting FastAPI server...
echo Frontend: http://localhost:8000
echo API Docs: http://localhost:8000/docs
echo.

python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
