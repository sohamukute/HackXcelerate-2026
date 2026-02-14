"""
LangChain task structuring chain for Cognitive-Aware Task Scheduler.

Converts natural language task descriptions into structured tasks with
cognitive metadata using a single LLM call.

CRITICAL: This is the ONLY module that uses LLM. All other logic is deterministic.
"""

import os
from typing import Tuple
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser
from pydantic import BaseModel, Field

from ..schemas.output_schema import (
    StructuredTask,
    TaskCategory,
    TaskDifficulty,
    TaskType
)


# ============================================================================
# LLM OUTPUT SCHEMA (for parsing)
# ============================================================================

class TaskPair(BaseModel):
    """Container for both current and previous structured tasks."""
    current_task: StructuredTask = Field(..., description="Structured current task")
    previous_task: StructuredTask = Field(..., description="Structured previous task")


# ============================================================================
# PROMPT TEMPLATE
# ============================================================================

TASK_STRUCTURING_PROMPT = """You are an expert task analysis AI for a cognitive-aware scheduling system.

Your job is to convert natural language task descriptions into structured data with cognitive metadata.

CRITICAL INSTRUCTIONS:
1. Infer task difficulty automatically - DO NOT ask the user
2. Estimate cognitive load score (0.0 = minimal mental effort, 1.0 = maximum mental effort)
3. Assign appropriate category: Academic, Work, Physical, or Personal
4. Be deterministic and consistent in your analysis
5. Return ONLY the structured JSON output, no explanations

DIFFICULTY INFERENCE GUIDELINES:
- Hard: Complex problem-solving, deep analysis, learning new concepts, creative work, high-stakes decisions
- Medium: Routine professional work, moderate complexity, familiar tasks with some challenge
- Low: Simple administrative tasks, basic communication, light review, routine activities

COGNITIVE LOAD GUIDELINES:
- 0.8-1.0: Intense focus required (research, complex coding, strategic planning)
- 0.5-0.7: Moderate concentration (meetings, writing, data analysis)
- 0.2-0.4: Light mental effort (emails, simple tasks, routine work)
- 0.0-0.1: Minimal effort (breaks, very simple tasks)

USER INPUT:
Current Task: {current_task_text}
Previous Task: {previous_task_text}

{format_instructions}

Return structured JSON for BOTH tasks."""


# ============================================================================
# LANGCHAIN CHAIN
# ============================================================================

def create_task_structuring_chain(
    model_name: str = "gpt-4o-mini",
    temperature: float = 0.2,
    api_key: str = None,
    use_gemini: bool = False
):
    """
    Create LangChain chain for task structuring.
    
    Supports both OpenAI and Google Gemini APIs.
    
    Args:
        model_name: Model to use (default: gpt-4o-mini for OpenAI, gemini-pro for Gemini)
        temperature: LLM temperature (default: 0.2 for deterministic outputs)
        api_key: API key (default: from OPENAI_API_KEY or GOOGLE_API_KEY env var)
        use_gemini: If True, use Google Gemini instead of OpenAI
    
    Returns:
        Configured LangChain chain
    
    Example:
        >>> # Using OpenAI
        >>> chain = create_task_structuring_chain()
        >>> # Using Gemini
        >>> chain = create_task_structuring_chain(use_gemini=True, api_key="your-gemini-key")
    """
    # Auto-detect which API to use based on environment variables
    if api_key is None:
        gemini_key = os.getenv("GOOGLE_API_KEY")
        openai_key = os.getenv("OPENAI_API_KEY")
        
        if gemini_key and not use_gemini:
            # Gemini key available, use it
            use_gemini = True
            api_key = gemini_key
        elif openai_key:
            api_key = openai_key
        elif gemini_key:
            use_gemini = True
            api_key = gemini_key
        else:
            raise ValueError(
                "No API key found. Set OPENAI_API_KEY or GOOGLE_API_KEY environment variable "
                "or pass api_key parameter."
            )
    
    # Initialize LLM based on provider
    if use_gemini:
        try:
            from langchain_google_genai import ChatGoogleGenerativeAI
            
            # Use gemini-pro if default OpenAI model was specified
            if model_name == "gpt-4o-mini":
                model_name = "gemini-pro"
            
            llm = ChatGoogleGenerativeAI(
                model=model_name,
                temperature=temperature,
                google_api_key=api_key
            )
        except ImportError:
            raise ImportError(
                "langchain-google-genai not installed. "
                "Install with: pip install langchain-google-genai"
            )
    else:
        llm = ChatOpenAI(
            model=model_name,
            temperature=temperature,
            api_key=api_key
        )
    
    # Create output parser
    parser = PydanticOutputParser(pydantic_object=TaskPair)
    
    # Create prompt template
    prompt = ChatPromptTemplate.from_template(TASK_STRUCTURING_PROMPT)
    
    # Build chain: prompt -> llm -> parser
    chain = prompt | llm | parser
    
    return chain


def structure_tasks(
    current_task_text: str,
    previous_task_text: str,
    model_name: str = "gpt-4o-mini",
    temperature: float = 0.2,
    api_key: str = None,
    use_gemini: bool = False
) -> Tuple[StructuredTask, StructuredTask]:
    """
    Convert natural language task descriptions into structured tasks.
    
    This is the main entry point for task structuring. It performs a SINGLE
    LLM call to process both tasks simultaneously.
    
    Supports both OpenAI and Google Gemini APIs.
    
    Args:
        current_task_text: User's description of current task
        previous_task_text: User's description of previous task
        model_name: Model to use (default: gpt-4o-mini for OpenAI)
        temperature: LLM temperature (default: 0.2)
        api_key: API key (optional, will auto-detect from env)
        use_gemini: If True, use Google Gemini instead of OpenAI
    
    Returns:
        Tuple of (current_task, previous_task) as StructuredTask objects
    
    Raises:
        ValueError: If API key is not found or LLM call fails
    
    Example:
        >>> # Using OpenAI
        >>> current, previous = structure_tasks(
        ...     "Deep dive into machine learning research papers",
        ...     "Checked and responded to routine emails"
        ... )
        >>> # Using Gemini
        >>> current, previous = structure_tasks(
        ...     "Deep dive into machine learning research papers",
        ...     "Checked and responded to routine emails",
        ...     use_gemini=True,
        ...     api_key="your-gemini-key"
        ... )
    """
    # Create chain
    chain = create_task_structuring_chain(
        model_name=model_name,
        temperature=temperature,
        api_key=api_key,
        use_gemini=use_gemini
    )
    
    # Create parser for format instructions
    parser = PydanticOutputParser(pydantic_object=TaskPair)
    
    # Invoke chain with both task descriptions
    try:
        result = chain.invoke({
            "current_task_text": current_task_text,
            "previous_task_text": previous_task_text,
            "format_instructions": parser.get_format_instructions()
        })
        
        return result.current_task, result.previous_task
    
    except Exception as e:
        raise ValueError(f"Failed to structure tasks: {str(e)}")


# ============================================================================
# FALLBACK FUNCTION (for testing without API key)
# ============================================================================

def create_mock_structured_task(
    text: str,
    difficulty: TaskDifficulty = TaskDifficulty.MEDIUM,
    cognitive_load: float = 0.5
) -> StructuredTask:
    """
    Create a mock structured task for testing without LLM.
    
    Args:
        text: Task description
        difficulty: Task difficulty
        cognitive_load: Cognitive load score
    
    Returns:
        StructuredTask: Mock structured task
    """
    return StructuredTask(
        title=text[:50] if len(text) > 50 else text,
        description=text,
        category=TaskCategory.WORK,
        type=TaskType.FLEXIBLE,
        inferred_difficulty=difficulty,
        cognitive_load_score=cognitive_load
    )
