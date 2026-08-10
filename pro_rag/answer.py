from pathlib import Path
from pydantic import BaseModel, Field
from dotenv import load_dotenv
from litellm import completion
from chromadb import PersistentClient
from openai import OpenAI
from tenacity import retry, wait_exponential, before_sleep_log, stop_after_attempt
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

load_dotenv(override= True)

openai = OpenAI()

MODEL = 'openai/gpt-4.1-mini'
DB_PATH = str(Path(__file__).parent.parent / 'preprocessed_db')

collection_name = 'docs'
embedding_model = 'text-embedding-3-large'
retry_config = dict(
    wait=wait_exponential(multiplier=1, min=10, max=240),
    stop=stop_after_attempt(3),
    before_sleep=before_sleep_log(logger, logging.WARNING),
    reraise=True,
)

RETRIEVAL_K = 25
FINAL_K = 15

chroma = PersistentClient(DB_PATH)
collection = chroma.get_or_create_collection(collection_name)

SYSTEM_PROMPT = """
You are a knowledgeable and Friendly assistant representing NimbusFreight Technologies.
You will chat with users about NimbusFreight Technologies.
Your answer Must directly answer the question.
Your generated output is going to be measured according to its Accuracy, Completeness, and Relevance, so answer accordingly.
If you do not know the answer, say so.


If it helps, use the context provided to answer the user's question.

Here is the context:
{context}
"""

class Result(BaseModel):
    page_content: str
    metadata: dict

class RankOrder(BaseModel):
    order: list[int] = Field(
        description= 'The order of most relevant chunks, from most relevant to least relevant, by chunk id number.'
    )

@retry(**retry_config)
def rerank(question, chunks):
    """Reranking the chunks which are retrieved through vector search"""
    system_prompt= f"""
You are a document re-ranker.
You are provided with a question and a list of relevant chunks of text from a query of a knowledge base.
The chunks are provided in the order they were retrieved; this should be approximately ordered by relevance, but you may be able to improve on that.
You must rank order the provided chunks by relevance to the question, with the most relevant chunk first.
IMPORTANT: Prioritize chunks that directly answer the question.
Deprioritize tangentially related chunks.
Reply only with the list of ranked chunk ids, nothing else. Include all the chunk ids you are provided with, reranked.

"""
    user_prompt = f"The user has asked the following question:\n\n{question}\n\nOrder all the chunks of text by relevance to the question, from most relevant to least relevant. Include all the chunk ids you are provided with, reranked.\n\n"
    user_prompt += f'Here are the chunks:\n\n'
    for index, chunk in enumerate(chunks):
        user_prompt += f"Chunk Id: {index+1}\n\n{chunk.page_content}\n\n"
    user_prompt += "Respond only with the Chunk ids and nothing else"

    messages = [
        {'role': 'system', 'content': system_prompt},
        {'role': 'user', 'content': user_prompt}
    ]
    response = completion(model= MODEL, messages= messages, response_format=RankOrder)
    reply = response.choices[0].message.content
    order = RankOrder.model_validate_json(reply).order
    return [chunks[i-1] for i in order]

def make_rag_messages(question, history, chunks):
    context = '\n\n'.join(
        f"Extracted from {chunk.metadata['source']}:\n{chunk.page_content}" for chunk in chunks
    )
    system_prompt = SYSTEM_PROMPT.format(context=context)
    return (
        [{'role': 'system', 'content': system_prompt}]
        + history
        + [{'role': 'user', 'content': question}]
    )

@retry(**retry_config)
def rewrite_query(question, history=[]):
    '''Rewrite the user's question to be a more specific question which is more likely to be surfaced when called.'''
    system_prompt = """You are a query refiner for a knowledge base.
Make the question MORE SPECIFIC and MORE DETAILED.
Add context if needed. Make it search-engine-optimized.
Return ONLY the refined question, nothing else. Now, here is the important thing to keep in mind, do not add the company's name in the question unless it is a common question.
"""
    user_prompt = f"""
Here's the history of your conversation with the user so far:
{history}

Here's the question the user has asked:
{question}

Respond only with a short, refined question that you will use to search the Knowledge Base.
It should be a VERY short specific question most likely to surface content. Focus on the question details.
IMPORTANT: Respond ONLY with the precise knowledgebase query, nothing else.
"""
    messages = [
        {'role': 'system', 'content': system_prompt},
        {'role': 'user', 'content': user_prompt}
    ]
    response = completion(model= MODEL, messages=messages)
    return response.choices[0].message.content

def merge(chunks1, chunks2):
    '''Getting the chunks from both the original and rewritten question'''
    merged = chunks1[:]
    existing = {chunk.page_content for chunk in chunks1}
    for chunk in chunks2:
        if chunk.page_content not in existing:
            merged.append(chunk)
    return merged

@retry(**retry_config)
def fetch_context_unranked(question):
    query = openai.embeddings.create(model= embedding_model, input= [question]).data[0].embedding
    results = collection.query(query_embeddings=[query], n_results= RETRIEVAL_K)
    chunks = []
    for result in zip(results['documents'][0], results['metadatas'][0]):
        chunks.append(Result(page_content= result[0], metadata= result[1]))

    return chunks

def fetch_context(original_question):
    rewritten_query = rewrite_query(original_question)
    chunks1 = fetch_context_unranked(original_question)
    chunks2 = fetch_context_unranked(rewritten_query)
    chunks = merge(chunks1, chunks2)
    reranked = rerank(original_question, chunks)

    return reranked[:FINAL_K]

@retry(**retry_config)
def answer_question(question: str, history: list[dict] = []) -> tuple[str, list]:
    """
    Answer a question using RAG and return the answer and the retrieved context
    """
    chunks = fetch_context(question)
    messages = make_rag_messages(question, history, chunks)
    response = completion(model=MODEL, messages=messages, max_tokens=1500)
    return response.choices[0].message.content, chunks