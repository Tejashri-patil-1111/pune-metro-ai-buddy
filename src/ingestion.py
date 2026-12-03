"""
Milestone 5: Cloud Data Ingestion & Vector Indexing (Supports .md, .pdf, and Cloud OCR)
1. Uploads Pune Metro documents (.md & .pdf) to Azure Blob Storage.
2. Extracts text from Markdown and PDF files (falls back to Azure AI Document Intelligence OCR for image PDFs).
3. Splits text into overlapping chunks.
4. Generates vector embeddings using Azure OpenAI.
5. Creates/updates Azure AI Search vector index and uploads documents.
"""
import hashlib
from pathlib import Path
from pypdf import PdfReader
from openai import AzureOpenAI
from azure.storage.blob import BlobServiceClient
from azure.core.credentials import AzureKeyCredential
from azure.search.documents import SearchClient
from azure.ai.documentintelligence import DocumentIntelligenceClient
from azure.search.documents.indexes import SearchIndexClient
from azure.search.documents.indexes.models import (
    SearchIndex,
    SimpleField,
    SearchableField,
    SearchField,
    SearchFieldDataType,
    VectorSearch,
    HnswAlgorithmConfiguration,
    VectorSearchProfile,
)

from src.config import settings, ROOT_DIR
from src.logger import app_logger


def upload_docs_to_blob(files: list[Path]):
    """Upload all .md and .pdf files from data/ to Azure Blob Storage."""
    if not settings.AZURE_STORAGE_CONNECTION_STRING:
        app_logger.warning("AZURE_STORAGE_CONNECTION_STRING missing. Skipping Blob upload.")
        return

    app_logger.info("Connecting to Azure Blob Storage...")
    blob_service_client = BlobServiceClient.from_connection_string(
        settings.AZURE_STORAGE_CONNECTION_STRING
    )
    container_client = blob_service_client.get_container_client(
        settings.AZURE_STORAGE_CONTAINER_NAME
    )

    if not container_client.exists():
        container_client.create_container()
        app_logger.info(f"Created Azure Blob container: {settings.AZURE_STORAGE_CONTAINER_NAME}")

    for file_path in files:
        blob_client = container_client.get_blob_client(file_path.name)
        with open(file_path, "rb") as data:
            blob_client.upload_blob(data, overwrite=True)
        app_logger.info(f"Uploaded to Azure Blob Storage: {file_path.name}")


def extract_text_with_doc_intelligence(file_path: Path) -> str:
    """Use Azure AI Document Intelligence (prebuilt-read) to OCR image-based PDFs."""
    if not settings.AZURE_DOC_INTEL_ENDPOINT or not settings.AZURE_DOC_INTEL_KEY:
        app_logger.warning("Document Intelligence credentials not set in .env. Skipping OCR.")
        return ""

    app_logger.info(f"Running Azure AI Document Intelligence OCR on {file_path.name}...")
    client = DocumentIntelligenceClient(
        endpoint=settings.AZURE_DOC_INTEL_ENDPOINT,
        credential=AzureKeyCredential(settings.AZURE_DOC_INTEL_KEY),
    )
    with open(file_path, "rb") as f:
        poller = client.begin_analyze_document(
            model_id="prebuilt-read",
            body=f,
            content_type="application/pdf",
        )
    result = poller.result()
    return result.content or ""


def extract_text_from_file(file_path: Path) -> str:
    """Extract plain text from .md or .pdf (with Azure Document Intelligence OCR fallback)."""
    suffix = file_path.suffix.lower()
    if suffix == ".md":
        return file_path.read_text(encoding="utf-8")
    elif suffix == ".pdf":
        reader = PdfReader(str(file_path))
        pages_text = []
        for page_num, page in enumerate(reader.pages, start=1):
            text = page.extract_text()
            if text and text.strip():
                pages_text.append(f"[Page {page_num}]\n{text}")

        if pages_text:
            return "\n\n".join(pages_text)

        # Fallback to Azure Cloud OCR if pypdf extracted nothing (scanned/image PDF)
        app_logger.info(f"No selectable text in {file_path.name}. Falling back to Azure Cloud OCR...")
        return extract_text_with_doc_intelligence(file_path)
    return ""


def chunk_text(text: str, chunk_size: int = 900, overlap: int = 150) -> list[str]:
    """Split text into overlapping chunks while preserving readability."""
    chunks = []
    start = 0
    text_length = len(text)

    while start < text_length:
        end = start + chunk_size
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        start += (chunk_size - overlap)
    return chunks


def create_search_index():
    """Create or update the vector search index in Azure AI Search."""
    app_logger.info(f"Creating/updating Azure AI Search index: {settings.AZURE_SEARCH_INDEX_NAME}")
    index_client = SearchIndexClient(
        endpoint=settings.AZURE_SEARCH_ENDPOINT,
        credential=AzureKeyCredential(settings.AZURE_SEARCH_API_KEY),
    )

    fields = [
        SimpleField(name="id", type=SearchFieldDataType.String, key=True),
        SearchableField(name="source_file", type=SearchFieldDataType.String, filterable=True),
        SearchableField(name="content", type=SearchFieldDataType.String),
        SearchField(
            name="content_vector",
            type=SearchFieldDataType.Collection(SearchFieldDataType.Single),
            searchable=True,
            vector_search_dimensions=1536,  # text-embedding-3-small dimension size
            vector_search_profile_name="pune-metro-hnsw-profile",
        ),
    ]

    vector_search = VectorSearch(
        algorithms=[HnswAlgorithmConfiguration(name="pune-metro-hnsw")],
        profiles=[
            VectorSearchProfile(
                name="pune-metro-hnsw-profile",
                algorithm_configuration_name="pune-metro-hnsw",
            )
        ],
    )

    index = SearchIndex(
        name=settings.AZURE_SEARCH_INDEX_NAME,
        fields=fields,
        vector_search=vector_search,
    )
    index_client.create_or_update_index(index)
    app_logger.info("Azure AI Search index is ready.")


def run_ingestion():
    """Main ingestion pipeline for .md and .pdf documents."""
    data_dir = ROOT_DIR / "data"
    all_files = list(data_dir.glob("*.md")) + list(data_dir.glob("*.pdf"))

    if not all_files:
        app_logger.error("No .md or .pdf files found in data/ folder!")
        return

    app_logger.info(f"Found {len(all_files)} files to ingest: {[f.name for f in all_files]}")

    # 1. Upload raw files to Azure Blob Storage
    upload_docs_to_blob(all_files)

    # 2. Ensure Vector Search Index exists in Azure AI Search
    create_search_index()

    # 3. Initialize Azure OpenAI & Azure Search clients
    openai_client = AzureOpenAI(
        azure_endpoint=settings.AZURE_OPENAI_ENDPOINT,
        api_key=settings.AZURE_OPENAI_API_KEY,
        api_version=settings.AZURE_OPENAI_API_VERSION,
    )
    search_client = SearchClient(
        endpoint=settings.AZURE_SEARCH_ENDPOINT,
        index_name=settings.AZURE_SEARCH_INDEX_NAME,
        credential=AzureKeyCredential(settings.AZURE_SEARCH_API_KEY),
    )

    # 4. Extract text, chunk, embed, and prepare documents
    documents_to_upload = []
    for file_path in all_files:
        app_logger.info(f"Extracting & processing: {file_path.name}")
        content = extract_text_from_file(file_path)
        if not content.strip():
            app_logger.warning(f"No extractable text found in {file_path.name}. Skipping.")
            continue

        chunks = chunk_text(content)
        app_logger.info(f"  -> Generated {len(chunks)} chunks from {file_path.name}")

        for idx, chunk in enumerate(chunks):
            emb_response = openai_client.embeddings.create(
                input=chunk,
                model=settings.AZURE_OPENAI_EMBEDDING_DEPLOYMENT,
            )
            vector = emb_response.data[0].embedding
            doc_id = hashlib.md5(f"{file_path.name}_{idx}".encode()).hexdigest()

            documents_to_upload.append({
                "id": doc_id,
                "source_file": file_path.name,
                "content": chunk,
                "content_vector": vector,
            })

    if not documents_to_upload:
        app_logger.error("No chunks generated to upload.")
        return

    # Upload in batches of 100 to handle large PDFs safely
    batch_size = 100
    total_succeeded = 0
    for i in range(0, len(documents_to_upload), batch_size):
        batch = documents_to_upload[i : i + batch_size]
        result = search_client.upload_documents(documents=batch)
        total_succeeded += sum(1 for r in result if r.succeeded)

    app_logger.info(
        f"Ingestion complete! Successfully indexed {total_succeeded}/{len(documents_to_upload)} chunks into Azure AI Search."
    )


if __name__ == "__main__":
    run_ingestion()