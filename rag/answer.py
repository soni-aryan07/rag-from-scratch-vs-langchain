from pathlib import Path
from langchain_chroma import Chroma
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_core.messages import HumanMessage, SystemMessage, convert_to_messages
from langchain_core.documents import Document
from dotenv import load_dotenv

load_dotenv(override=True)
MODEL = 'gpt-4.1-nano'
DB_NAME = str(Path(__file__).parent.parent / 'vector_db')

embeddings = OpenAIEmbeddings(model= 'text-embedding-3-large')
RETRIEVAL_K = 20

vectorstore = Chroma(persist_directory= DB_NAME, embedding_function= embeddings)
retriever = vectorstore.as_retriever()
llm = ChatOpenAI(temperature= 0, model_name= MODEL)

SYSTEM_PROMPT = """
You are friendly and knowledgeable representator of a company called NimbusFreight Technologies.
You are chatting with the customers about NimbusFreight Technologies.
If relevant, you can use the information in the context.
If you do not know the answer, say so.
Context:
{context}
"""

def fetch_context(question: str) -> list[Document]:
    '''Retrieval of the relevant documents'''
    return retriever.invoke(question, k= RETRIEVAL_K)


def combined_message(question: str, history: list[dict] = []) -> str:
    '''Combining all the user messages to keep the context'''
    prior_parts = []
    for m in history:
        if m['role'] == 'user':
            content = m['content']
            # Handle content as either string or list
            if isinstance(content, list):
                text = "".join(
                    part.get("text", "") if isinstance(part, dict) else str(part)
                    for part in content
                )
            else:
                text = str(content)
            prior_parts.append(text)
    
    prior = '\n'.join(prior_parts)
    return prior + '\n' + question


def answer_question(question: str, history: list[dict] = []) -> tuple[str, list[dict]]:
    '''Answering the user question by using the relevant context'''

    combined = combined_message(question, history)
    docs = fetch_context(combined)
    context = '\n\n'.join(doc.page_content for doc in docs )
    system_message = SYSTEM_PROMPT.format(context= context)
    messages = [SystemMessage(content= system_message)]
    messages.extend(convert_to_messages(history))
    messages.append(HumanMessage(content=question))
    response = llm.invoke(messages)
    return response.content, docs
