"""
Milestone 6: Core RAG Engine
1. Embeds user query with Azure OpenAI.
2. Performs Hybrid Search (Vector + Keyword) in Azure AI Search.
3. Generates grounded commuter response with gpt-4.1-mini.
4. Logs query, response, sources, latency, and tokens via Dual Logger.
"""
import time
from openai import AzureOpenAI
from azure.core.credentials import AzureKeyCredential
from azure.search.documents import SearchClient
from azure.search.documents.models import VectorizedQuery

from src.config import settings
from src.database import init_db
from src.logger import app_logger, log_query_to_db

# Ensure DB tables exist
init_db()

# Initialize Azure Clients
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

SYSTEM_PROMPT = """You are the official Pune Metro AI Commuter Assistant.
Answer the commuter's question accurately and concisely using ONLY the provided context below.
- Cover routes across Purple Line (PCMC–Swargate), Aqua Line (Vanaz–Ramwadi), and Pink Line (District Court–Hinjawadi Phase 3).
- Always mention interchange at District Court (Civil Court) if a journey requires switching lines.
- If the answer is not present in the context, politely say you do not have that verified information.
- Respond in the same language as the user (English, Marathi, or Hindi)."""


def ask_pune_metro(user_query: str, top_k: int = 4) -> dict:
    """Execute full RAG pipeline and log telemetry."""
    start_time = time.perf_counter()
    app_logger.info(f"Received commuter query: {user_query}")

    try:
        # 1. Generate query embedding
        emb_res = openai_client.embeddings.create(
            input=user_query,
            model=settings.AZURE_OPENAI_EMBEDDING_DEPLOYMENT,
        )
        query_vector = emb_res.data[0].embedding

        # 2. Hybrid Search (Vector + Keyword) in Azure AI Search
        vector_query = VectorizedQuery(
            vector=query_vector,
            k_nearest_neighbors=top_k,
            fields="content_vector",
        )
        results = search_client.search(
            search_text=user_query,
            vector_queries=[vector_query],
            select=["content", "source_file"],
            top=top_k,
        )

        context_chunks = []
        sources = []
        for doc in results:
            context_chunks.append(f"[Source: {doc['source_file']}]\n{doc['content']}")
            if doc["source_file"] not in sources:
                sources.append(doc["source_file"])

        context_text = "\n\n---\n\n".join(context_chunks)

        # 3. Generate grounded answer using gpt-4.1-mini
        user_prompt = f"Context:\n{context_text}\n\nCommuter Question: {user_query}"
        completion = openai_client.chat.completions.create(
            model=settings.AZURE_OPENAI_CHAT_DEPLOYMENT,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.2,
        )

        answer = completion.choices[0].message.content
        tokens_used = completion.usage.total_tokens if completion.usage else 0
        latency_ms = (time.perf_counter() - start_time) * 1000

        # 4. Dual Logging (File + DB)
        log_query_to_db(
            user_query=user_query,
            bot_response=answer,
            sources=sources,
            latency_ms=latency_ms,
            tokens_used=tokens_used,
            status="SUCCESS",
        )

        return {
            "answer": answer,
            "sources": sources,
            "latency_ms": round(latency_ms, 2),
            "tokens_used": tokens_used,
        }

    except Exception as e:
        latency_ms = (time.perf_counter() - start_time) * 1000
        app_logger.error(f"RAG Pipeline Error: {e}")
        log_query_to_db(
            user_query=user_query,
            bot_response=str(e),
            sources=[],
            latency_ms=latency_ms,
            tokens_used=0,
            status="ERROR",
        )
        raise


if __name__ == "__main__":
    test_q = "How do I travel from Vanaz to Hinjawadi Phase 3, and where do I change trains?"
    res = ask_pune_metro(test_q)
    print("\n" + "=" * 60)
    print("🤖 Answer:\n", res["answer"])
    print("=" * 60)
    print(f"📄 Sources: {res['sources']}")
    print(f"⏱️ Latency: {res['latency_ms']} ms | 🪙 Tokens: {res['tokens_used']}")