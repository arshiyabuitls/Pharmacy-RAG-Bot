
from pathlib import Path
from io import BytesIO

from pypdf import PdfReader
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_ollama import OllamaEmbeddings
from langchain_community.vectorstores import FAISS

from config import OLLAMA_BASE_URL


# --------------------------------
# Paths and configuration
# --------------------------------

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
VECTORSTORE_DIR = BASE_DIR / "vectorstore"

EMBEDDING_MODEL = "nomic-embed-text"

splitter = RecursiveCharacterTextSplitter(
    chunk_size=700,
    chunk_overlap=100
)

embeddings = OllamaEmbeddings(
    model=EMBEDDING_MODEL,
    base_url=OLLAMA_BASE_URL
)


# --------------------------------
# Load existing vector database
# --------------------------------

def load_vectorstore():
    index_file = VECTORSTORE_DIR / "index.faiss"
    metadata_file = VECTORSTORE_DIR / "index.pkl"

    if index_file.exists() and metadata_file.exists():
        return FAISS.load_local(
            str(VECTORSTORE_DIR),
            embeddings,
            allow_dangerous_deserialization=True
        )

    return None


# --------------------------------
# Create vector database from text
# files when one does not exist
# --------------------------------

def build_knowledge_base():
    documents = []

    for file_path in DATA_DIR.glob("*.txt"):
        text = file_path.read_text(encoding="utf-8").strip()

        if text:
            documents.append(
                Document(
                    page_content=text,
                    metadata={"source": file_path.name}
                )
            )

    if not documents:
        raise ValueError(
            "No non-empty .txt files were found in the data folder."
        )

    chunks = splitter.split_documents(documents)

    VECTORSTORE_DIR.mkdir(parents=True, exist_ok=True)

    vectorstore = FAISS.from_documents(
        chunks,
        embeddings
    )

    vectorstore.save_local(str(VECTORSTORE_DIR))

    print(f"Knowledge base created with {len(chunks)} chunks.")

    return vectorstore


# --------------------------------
# Process an uploaded PDF
# --------------------------------

def extract_pdf_documents(pdf_bytes, filename):
    reader = PdfReader(BytesIO(pdf_bytes))

    documents = []

    for page_number, page in enumerate(reader.pages, start=1):
        text = (page.extract_text() or "").strip()

        if text:
            documents.append(
                Document(
                    page_content=text,
                    metadata={
                        "source": filename,
                        "page": page_number
                    }
                )
            )

    if not documents:
        raise ValueError(
            "No extractable text was found. "
            "The PDF may be scanned and require OCR."
        )

    return documents


# --------------------------------
# Add an uploaded PDF to FAISS
# --------------------------------

def add_pdf_to_knowledge_base(pdf_bytes, filename):
    documents = extract_pdf_documents(
        pdf_bytes,
        filename
    )

    chunks = splitter.split_documents(documents)

    if not chunks:
        raise ValueError("No searchable text chunks were created.")

    vectorstore = load_vectorstore()

    if vectorstore is None:
        # Build from the original .txt files first.
        vectorstore = build_knowledge_base()

    # Add the new PDF chunks to the existing database.
    vectorstore.add_documents(chunks)

    VECTORSTORE_DIR.mkdir(parents=True, exist_ok=True)

    vectorstore.save_local(str(VECTORSTORE_DIR))

    return len(chunks)


# --------------------------------
# Run directly to build the
# original knowledge base
# --------------------------------

if __name__ == "__main__":
    build_knowledge_base()