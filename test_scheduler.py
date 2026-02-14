"""
Test script for Cognitive-Aware Task Scheduler.

This script demonstrates the complete pipeline with example data.
"""

import json
from cognitive_scheduler.pipeline.main_orchestrator import run_scheduler


def test_scheduler():
    """Test the scheduler with example inputs."""
    
    # Example weekly routine
    weekly_routine = {
        "monday": [
            {
                "start_time": "09:00",
                "end_time": "10:00",
                "title": "Team Standup",
                "description": "Daily team sync meeting",
                "category": "Work",
                "type": "Fixed",
                "estimated_duration_minutes": 60
            },
            {
                "start_time": "12:00",
                "end_time": "13:00",
                "title": "Lunch Break",
                "description": "Lunch and rest",
                "category": "Personal",
                "type": "Fixed",
                "estimated_duration_minutes": 60
            },
            {
                "start_time": "16:00",
                "end_time": "17:00",
                "title": "Client Meeting",
                "description": "Weekly client status update",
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
    
    print("=" * 70)
    print("COGNITIVE-AWARE TASK SCHEDULER - TEST")
    print("=" * 70)
    print()
    
    try:
        result = run_scheduler(
            current_task_text="Deep analysis of machine learning research papers on transformers and attention mechanisms",
            previous_task_text="Responded to routine emails and Slack messages",
            weekly_routine=weekly_routine,
            user_id="test_user"
        )
        
        print("\n" + "=" * 70)
        print("TEST PASSED ✅")
        print("=" * 70)
        print("\nKey Results:")
        print(f"  • Fatigue Score: {result['tlx_analysis']['fatigue_score']}/100")
        print(f"  • Energy State: {result['tlx_analysis']['energy_state']}")
        print(f"  • Free Slots: {len(result['free_slots'])}")
        print(f"  • Timetable Entries: {len(result['generated_timetable'])}")
        
        # Save output
        with open("test_output.json", "w") as f:
            json.dump(result, indent=2, fp=f)
        print("\n  • Output saved to: test_output.json")
        
        return True
        
    except Exception as e:
        print("\n" + "=" * 70)
        print("TEST FAILED ❌")
        print("=" * 70)
        print(f"\nError: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = test_scheduler()
    exit(0 if success else 1)
