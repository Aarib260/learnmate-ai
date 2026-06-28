import chromadb
from chromadb.utils import embedding_functions
import PyPDF2
import uuid

# setup chromadb in memory
client = chromadb.Client()
embedding_fn = embedding_functions.SentenceTransformerEmbeddingFunction(
    model_name="all-MiniLM-L6-v2"
)

# Global Connection.
collection = None

def chunk_text(text, chunk_size=500, overlap=50):
    """Split text into overlapping chunks."""
    words = text.split()
    chunks = []
    i = 0
    while i < len(words):
        chunk = " ".join(words[i:i + chunk_size])
        chunks.append(chunk)
        i += chunk_size - overlap
    return chunks


def load_pdf_into_chroma(pdf_file):
    """Extract PDF text, chunk it, store in ChromaDB"""
    global collection

    # Extract Text
    reader = PyPDF2.PdfReader(pdf_file)
    text = ""
    for page in reader.pages:
        text += page.extract_text()

    # Create fresh collection (reset on new upload)
    try:
        client.delete_collection("study_docs")
    except:
        pass

    collection = client.create_collection(
        name="study_docs",
        embedding_function=embedding_fn
    )

    # Chunk and store
    chunks = chunk_text(text)
    for i, chunk in enumerate(chunks):
        collection.add(
            documents=[chunk],
            ids=[str(uuid.uuid4())]
        )
    return text, len(chunks)


def load_text_into_chroma(text):
    """Chunk plain text and store in ChromaDB (used for sample documents)."""
    global collection

    try:
        client.delete_collection("study_docs")
    except:
        pass

    collection = client.create_collection(
        name="study_docs",
        embedding_function=embedding_fn
    )

    chunks = chunk_text(text)
    for i, chunk in enumerate(chunks):
        collection.add(
            documents=[chunk],
            ids=[str(uuid.uuid4())]
        )

    return len(chunks)


def search_relevant_chunks(query, n_results=4):
    """Find the most relevant chunks for a question."""
    global collection
    if collection is None or collection.count() == 0:
        return ""

    results = collection.query(
        query_texts=[query],
        n_results=min(n_results, collection.count())
    )

    chunks = results["documents"][0]
    if not chunks:
        return ""
    return "\n\n".join(chunks)