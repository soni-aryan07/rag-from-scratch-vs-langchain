import json
from pathlib import Path
from pydantic import BaseModel, Field

TEST_FILE = str(Path(__file__).parent / 'nimbusfreight_eval_questions.jsonl')

class TestQuestion(BaseModel):
    '''Test questions with expected keywords and reference answer!'''

    question: str = Field(description= "A question to ask the Rag system")
    keywords: list[str] = Field(description= "Keywords that must appear in retrieved context")
    reference_answer: str = Field(description= "The reference answer for this question")
    category: str = Field(description= "Question category (e.g., direct fact, numerical, multi-hop, and out of scope)")

def load_tests():
    '''Loading all the test in a list of dictionary'''

    tests = []
    with open(TEST_FILE, 'r', encoding= 'utf-8') as f:
        for line in f:
            data = json.loads(line.strip())
            tests.append(TestQuestion(**data))

    return tests