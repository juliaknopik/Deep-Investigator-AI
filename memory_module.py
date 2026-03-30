import os
from dotenv import load_dotenv
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_core.documents import Document

load_dotenv()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_DIR = os.path.join(BASE_DIR, "db_memory")

if not os.path.exists(DB_DIR):
    os.makedirs(DB_DIR)

embeddings = OpenAIEmbeddings(model="text-embedding-3-small")

vector_db = Chroma(
    persist_directory=DB_DIR,
    embedding_function=embeddings,
    collection_name="research_archive"
)

def save_to_memory(text: str, source_url: str):
    if not text or len(text) < 10:  
        return
        
    safe_url = source_url if source_url else "no_source"
    doc = Document(page_content=text, metadata={"source": safe_url})
    
    vector_db.add_documents([doc])
    
    if hasattr(vector_db, "persist"):
        vector_db.persist() 
    print(f"✅ Recorded and committed to memory:{safe_url}")

def search_memory(query: str, k=2):
    """Searches the database and returns the context or None if nothing is found"""
    try:
        results = vector_db.similarity_search(query, k=k)
        
        if not results:
            return None
            
        context_parts = []
        for res in results:
            source_url = res.metadata.get("source", "no_source")
            context_parts.append(f"--- SOURCE_URL: {source_url} ---\nCONTENTS:: {res.page_content}")
            
        context = "\n\n".join(context_parts)
        return context
        
    except Exception as e:
        print(f"⚠️ Error while searching memory: {e}")
        return None

def get_memory_stats():
    try:
        count = len(vector_db.get()['ids'])
        print(f"📊 I currently have: {count} pieces of knowledge in my memory.")
        return count
    except Exception as e:
        print(f"📊 The database is still empty or unavailable.")
        return 0
        
def clear_memory():
    """Complete knowledge base cleanup"""
    try:
        results = vector_db.get()
        ids = results['ids']
        
        if ids:
            vector_db.delete(ids=ids)
            vector_db.persist() # Forcing changes to be saved to disk
            return True, len(ids)
        return False, 0
    except Exception as e:
        print(f"⚠️ Error while clearing memory: {e}")
        return False, 0
        
def is_url_visited(url: str) -> bool:
    """
    Prevents duplicate work. Checks if a given link has already been read
    by searching for it in the document metadata.
    """
    try:
        results = vector_db.get(where={"source": url})
        return len(results['ids']) > 0
    except Exception as e:
        print(f"⚠️ Error checking URL in memory: {e}")
        return False