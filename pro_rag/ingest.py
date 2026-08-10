from pathlib import Path
from openai import OpenAI
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from chromadb import PersistentClient
from litellm import completion
from multiprocessing import Pool
from tenacity import retry, wait_exponential, before_sleep_log, stop_after_attempt
from tqdm import tqdm
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

load_dotenv(override=True)

MODEL = 'openai/gpt-4.1-mini'
KNOWLEDGE_BASE = Path(__file__).parent.parent / 'knowledge-base'
DB_NAME = str(Path(__file__).parent.parent / "preprocessed_db")
AVERAGE_CHUNK_SIZE = 100
WORKERS = 10
retry_config = dict(
    wait=wait_exponential(multiplier=1, min=10, max=240),
    stop=stop_after_attempt(3),
    before_sleep=before_sleep_log(logger, logging.WARNING),
    reraise=True,
)

embedding_model = 'text-embedding-3-large'
collection_name = 'docs'

openai = OpenAI()

class Result(BaseModel):
    page_content: str
    metadata: dict

class Chunk(BaseModel):
    headline: str= Field(
        description= 'A short heading for this chunk, only a few words, which is most likely to be surfaced while retrieving.'
    )
    summary: str= Field(
        description= 'A short summary of this chunk which only includes important information about it, so as to answer the common questions.'
    )
    original_text: str= Field(
        description= 'Here comes the original text from the document, exactly as is, no change in any way.'
    )

    def as_result(self, document):
        metadata = {'source': document['source'], 'type': document['type']}
        return Result(
            page_content= self.headline + '\n' + self.summary + '\n' + self.original_text,
            metadata= metadata
        )

class Chunks(BaseModel):
    chunks: list[Chunk]


def fetch_documents():
    '''Fetching all the documents from the Knowledge base'''

    documents = []

    for folder in KNOWLEDGE_BASE.iterdir():
        doc_type = folder.name
        for file in folder.rglob('*.md'):
            with open(file, 'r', encoding= 'utf-8') as f:
                documents.append({'type': doc_type, 'source': file.as_posix(), 'text': f.read()})

    print(f'Loaded {len(documents)} documents')
    return documents

def make_prompts(document):
    how_many = (len(document['text']) / AVERAGE_CHUNK_SIZE) + 1

    system_prompt = f"""
You take a document and split the document into overlapping chunks for the KnowledgeBase.
A chatbot will use these chunks to answer user's questions about the company.
You should divide up the document as you see fit, being sure that the entire document is returned across the chunks - don't leave anything out.
This document should probably be split into at least {how_many} chunks, but you can have more or less as appropriate, ensuring that there are individual chunks to answer specific questions.
There should be overlap between the chunks as appropriate; typically about 25% overlap or about 50 words, so you have the same text in multiple chunks for best retrieval results.

For each chunk, you should provide a headline, a summary, and the original text of the chunk.
Together your chunks should represent the entire document with overlap.

"""
    user_prompt = f"""
The documents are from the shared drive of a company called NimbusFreight Technologies.
The document is of type: {document['type']}.
The document has been retrieved from: {document['source']}.

Here is the document:
{document['text']}

Respond only with the chunks.
"""
    messages = [
        {"role": 'system', "content": system_prompt},
        {"role": "user", "content": user_prompt}
    ]
    return messages

@retry(**retry_config)
def process_document(document):
    messages = make_prompts(document)
    response = completion(model= MODEL, messages=messages, response_format=Chunks)
    reply = response.choices[0].message.content
    docs_as_chunks = Chunks.model_validate_json(reply).chunks
    return [chunk.as_result(document) for chunk in docs_as_chunks]

def create_chunks(documents):
    'Create chunks using Pool from multiprocessing'

    chunks = []
    with Pool(processes=WORKERS) as pool:
        for result in tqdm(pool.imap_unordered(process_document, documents), total= len(documents)):
            chunks.extend(result)

    return chunks

def create_embeddings(chunks):
    chroma = PersistentClient(DB_NAME)

    if collection_name in [c.name for c in chroma.list_collections()]:
        chroma.delete_collection(collection_name)

    text = [chunk.page_content for chunk in chunks]
    emb = openai.embeddings.create(model=embedding_model, input= text).data
    vectors = [e.embedding for e in emb]
    collection = chroma.get_or_create_collection(collection_name)

    ids = [str(i) for i in range(len(chunks))]
    metas = [chunk.metadata for chunk in chunks]

    collection.add(ids= ids, embeddings= vectors, documents= text, metadatas= metas)

    print(f'Vectorstore created with {collection.count()} documents')

if __name__ == '__main__':
    documents = fetch_documents()
    chunks = create_chunks(documents)
    create_embeddings(chunks)
    print("Ingestion Complete!")
    