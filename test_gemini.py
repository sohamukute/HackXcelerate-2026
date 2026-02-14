"""
Quick test of Gemini API integration.
"""

import os
os.environ["GOOGLE_API_KEY"] = "AIzaSyDbE_C2qKtvwsLNHS7N6ENXqDTuzsPJYqE"

from cognitive_scheduler.llm.task_structuring_chain import structure_tasks

print("Testing Gemini API integration...")
print()

try:
    current, previous = structure_tasks(
        current_task_text="Solve advanced graph theory problems and implement Dijkstra and Floyd Warshall algorithms",
        previous_task_text="Solved 3 hours of competitive programming dynamic programming questions",
        use_gemini=True
    )
    
    print("✅ SUCCESS! Gemini API working!")
    print()
    print("Current Task:")
    print(f"  Title: {current.title}")
    print(f"  Difficulty: {current.inferred_difficulty.value}")
    print(f"  Cognitive Load: {current.cognitive_load_score}")
    print()
    print("Previous Task:")
    print(f"  Title: {previous.title}")
    print(f"  Difficulty: {previous.inferred_difficulty.value}")
    print(f"  Cognitive Load: {previous.cognitive_load_score}")
    
except Exception as e:
    print(f"❌ Error: {str(e)}")
    import traceback
    traceback.print_exc()
