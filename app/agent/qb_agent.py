from pydantic import BaseModel
from typing import List, Optional, Dict, Literal
from dotenv import load_dotenv
from ..tools.grammar_tool import generate_grammar_mcqs
from ..tools.comprehension_tool import generate_comprehension_passages
from ..tools.validate_question_quality_tool import validate_question_quality

load_dotenv()

class QuestionOutput(BaseModel):
    topic: Optional[str] = None
    difficulty: Optional[str] = None
    passage: Optional[str] = None
    question: str
    options: Optional[Dict[Literal["a", "b", "c", "d"], str]] = None
    correct_answer: Optional[Literal["a", "b", "c", "d"]] = None
    explanation: Optional[str] = None

class QuestionBankOutput(BaseModel):
    questions: List[QuestionOutput]


def _generate_and_validate_questions(type: str, topic: str, difficulty: str, count: int) -> QuestionBankOutput:
    if type == "grammar":
        generated = generate_grammar_mcqs(topic=topic, difficulty=difficulty, count=count)
    elif type == "comprehension":
        generated = generate_comprehension_passages(topic=topic, difficulty=difficulty, count=count)
    else:
        raise ValueError(f"Unsupported question type: {type}")

    validated = validate_question_quality(
        questions=generated,
        type=type,
        topic=topic,
        difficulty=difficulty,
        count=count,
    )

    return QuestionBankOutput.model_validate_json(validated)

async def run_agent(type: str, topic: str, difficulty: str, count: str):
    print(f"AGENT: Running agent for topic: {topic} with difficulty: {difficulty} and count: {count} and type: {type}")
    print("AGENT: Running deterministic one-pass generation and validation...")

    question_count = int(count)
    structured = _generate_and_validate_questions(type, topic, difficulty, question_count)
    print(f"AGENT: Structured output received: {structured}")

    # inject topic + difficulty (known from input) into each question for DB storage
    questions = [
        {**q.model_dump(), "topic": topic, "difficulty": difficulty}
        for q in structured.questions
    ]

    return {
        "message": "Agent execution complete at agent level",
        "questions": questions,
        "type": type,
        "topic": topic,
        "difficulty": difficulty,
        "count": question_count
    }