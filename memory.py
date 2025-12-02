# memory.py
from langchain_community.vectorstores import Chroma
from langchain_openai import OpenAIEmbeddings
from langchain.schema import Document

# --- Configuration ---
CHROMA_PATH = "chroma_data/"
COLLECTION_NAME = "agent_memory"
embeddings = OpenAIEmbeddings()

def get_vector_store():
    """Initializes and returns the Chroma vector store."""
    vector_store = Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=embeddings,
        persist_directory=CHROMA_PATH
    )
    return vector_store

def add_to_memory(task_description: str, result: str, metadata: dict = None):
    """Saves a completed task and its result to memory."""
    content = f"TASK: {task_description}\nRESULT: {result}"
    doc = Document(page_content=content, metadata=metadata or {})
    print(f"\n[MEMORY]: Adding completed task to memory: {task_description[:50]}...")
    get_vector_store().add_documents([doc])

def retrieve_context(query: str, k: int = 3) -> str:
    """Retrieves the top k most relevant memory snippets as context for the agent."""
    try:
        retriever = get_vector_store().as_retriever(k=k)
        docs = retriever.invoke(query)
        
        # Format the retrieved documents for the LLM prompt
        context = "\n---\n".join([doc.page_content for doc in docs])
        
        if context:
            return f"\nPAST CONTEXT/MEMORY (RETRIEVED):\n{context}\n---"
        else:
            return "" # Return empty string if no relevant context is found
            
    except Exception as e:
        print(f"Error retrieving context from memory: {e}")
        return ""