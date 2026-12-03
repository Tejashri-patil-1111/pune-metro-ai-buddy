# 🚇 Pune Metro AI Commuter Assistant — Complete Interview Preparation & Architecture Guide

> **Purpose:** Complete revision document covering the Problem Statement, 100% Azure Cloud Architecture, All 8 Completed Milestones, Engineering Decisions, Real-World Debugging Lessons, and Interview Q&A.

---

## 1. Problem Statement

General-purpose LLMs (like ChatGPT) have three major limitations for public transit and enterprise domains:
1. **No Private / Hyper-Local Knowledge:** They lack accurate, up-to-date details on local infrastructure such as Pune Metro's newly operational **Pink Line (Line 3: District Court to Hinjawadi Phase 3)**, exact fare slabs, student discounts, and WhatsApp ticketing workflows.
2. **Hallucination Risk:** When asked specific route or interchange questions (e.g., *"Where do I change trains from Vanaz to Hinjawadi?"*), a standard LLM may invent non-existent stations or wrong fares.
3. **Unreadable Scanned Brochures & Lack of Observability:** Official transit PDFs are often image-based brochures without selectable text, and production AI systems require telemetry—tracking queries, retrieved sources, latency, token usage, and error logs.

### Solution
Built an **end-to-end Retrieval-Augmented Generation (RAG) system 100% on Microsoft Azure** that:
- Ingests both `.md` and image-based `.pdf` files using **Azure AI Document Intelligence (Cloud OCR)** + `pypdf`.
- Indexes vectors in **Azure AI Search (HNSW)** and answers questions via **Microsoft Foundry (`gpt-4.1-mini`)** using **Hybrid Search**.
- Exposes a decoupled **FastAPI** backend and a **Metro-themed Streamlit** commuter UI.
- Logs every interaction to **both timestamped log files and a SQL database**.
- Automates testing and Azure deployment via **GitHub Actions CI/CD**.

---

## 2. 100% Azure Cloud Architecture

```
[ Commuter / User ]
         │
         ▼
[ Streamlit Web UI (src/frontend.py) ]
         │  (HTTP REST JSON)
         ▼
[ FastAPI Backend Wrapper (src/main.py) ] ──► [ Dual Logger (src/logger.py) ]
         │                                       ├──► logs/azure_YYYY-MM-DD_HH-MM-SS.log
         │                                       └──► Azure PostgreSQL / SQLite (src/database.py)
         ▼
[ Core RAG Engine (src/rag_engine.py) ]
  ├── 1. Query Embedding ──► Azure OpenAI / Microsoft Foundry (text-embedding-3-small, 1536 dims)
  ├── 2. Hybrid Retrieval ─► Azure AI Search (HNSW Vector + Keyword: pune-metro-index)
  └── 3. Answer Synthesis ─► Azure OpenAI / Microsoft Foundry (gpt-4.1-mini)

[ Cloud Ingestion & OCR Pipeline (src/ingestion.py) ]
  ├── Local Docs (data/*.md, *.pdf)
  ├── Upload Raw Docs ──────► Azure Blob Storage (Container: pune-metro-docs)
  ├── Text / Cloud OCR ─────► pypdf + Azure AI Document Intelligence (prebuilt-read)
  ├── Chunk & Embed ────────► Azure OpenAI (text-embedding-3-small)
  └── Index Vectors ────────► Azure AI Search (pune-metro-index — 59/59 chunks indexed)
```

### Azure Services & Tech Stack Summary
| Layer | Technology / Azure Service | Role in Project |
| :--- | :--- | :--- |
| **Cloud Storage** | **Azure Blob Storage** | Stores raw Pune Metro `.md` and `.pdf` documents in `pune-metro-docs` container. |
| **Cloud OCR** | **Azure AI Document Intelligence** | `prebuilt-read` model extracts text from image-based/scanned PDFs (`WebPdf_Pune-Metro-Commuter-Guide.pdf`). |
| **Vector Database** | **Azure AI Search** | Stores 1536-dim vectors + text chunks (`pune-metro-index`) with HNSW + Hybrid Search. |
| **LLM & Embeddings** | **Microsoft Foundry (Azure OpenAI)** | `text-embedding-3-small` for embeddings; `gpt-4.1-mini` for grounded chat answers. |
| **Database Logging** | **SQLAlchemy (SQLite → Azure PostgreSQL)** | Persists `query_logs` table (query, answer, sources, latency, tokens, status). |
| **File Logging** | **Python `logging`** | Generates timestamped runtime logs (`logs/azure_YYYY-MM-DD_HH-MM-SS.log`). |
| **API Layer** | **FastAPI + Uvicorn + Pydantic** | Decouples frontend UI from RAG logic (`/health`, `/query`, `/logs`). |
| **Frontend UI** | **Streamlit** | Custom Metro-themed glassmorphic chat UI + live telemetry KPI dashboard. |
| **Packaging & CI/CD** | **`pyproject.toml` + Pytest + GitHub Actions** | Editable package install (`pip install -e .`), automated `pytest`, and Azure Web App CD. |

---

## 3. All 8 Milestones — Completed ✅

| Milestone | Status | Summary of Work |
| :--- | :--- | :--- |
| **Milestone 1: Project Structure & Env Setup** | ✅ **Completed** | Created `.venv_metro`, directory tree (`src/`, `data/`, `logs/`, `tests/`, `.github/workflows/`), `requirements.txt`, `pyproject.toml` (`pip install -e .`), `.gitignore`, `.env.example`, `README.md`. |
| **Milestone 2: Pune Metro Knowledge Base** | ✅ **Completed** | Created structured markdown files covering **Purple Line** (PCMC–Swargate), **Aqua Line** (Vanaz–Ramwadi), **Pink Line** (District Court–Hinjawadi Phase 3), District Court 3-line interchange, fares, WhatsApp ticketing (`+91 94201 01990`), bicycle & luggage rules, plus `Pune-Metro-Pink-Line-3-Details.md` & `WebPdf_Pune-Metro-Commuter-Guide.pdf`. |
| **Milestone 3: Dual Logging Engine** | ✅ **Completed** | Implemented `src/config.py` (Pydantic `BaseSettings`), `src/database.py` (SQLAlchemy `QueryLog` model), and `src/logger.py` (dual file + DB logging). Verified writes to `logs/azure_*.log` and `logs/pune_metro_logs.db`. |
| **Milestone 4: Azure Cloud Provisioning** | ✅ **Completed** | Provisioned Resource Group, Azure Blob Storage (`blobstgpunemetrorag`), Azure AI Search (`az-aisearch-pune-metro`), Azure AI Document Intelligence (`az-docint-ocr-pune-metro`), and Microsoft Foundry deployments (`text-embedding-3-small` & `gpt-4.1-mini`). |
| **Milestone 5: Cloud Ingestion, OCR & Vector Indexing** | ✅ **Completed** | Built `src/ingestion.py` with `pypdf` + Azure AI Document Intelligence (`prebuilt-read`) OCR fallback. Uploaded all 5 files to Blob Storage, extracted 35 chunks from the 11.6 MB image PDF, and indexed **59/59 chunks** into Azure AI Search. |
| **Milestone 6: Core RAG Engine** | ✅ **Completed** | Built `src/rag_engine.py`: embeds user query, runs Hybrid Search (Vector + Keyword) in Azure AI Search, constructs grounded prompt for `gpt-4.1-mini`, and logs latency + token usage. Verified District Court interchange answers across multiple sources. |
| **Milestone 7: FastAPI Backend Wrapper** | ✅ **Completed** | Built `src/main.py` with `/health`, `/query`, and `/logs` endpoints, CORS middleware, and Pydantic validation + Swagger `/docs`. |
| **Milestone 8: Streamlit UI, Pytest & GitHub Actions** | ✅ **Completed** | Built Metro-themed glassmorphic `src/frontend.py` (custom SVG metro background, 3-line badges, chat UI, live DB telemetry tab), `tests/test_api.py`, and `.github/workflows/ci-cd.yml`. |

---

## 4. Technical Deep Dive of Every Module

- **`src/config.py`**: Pydantic `BaseSettings` loading `.env` for Azure OpenAI, AI Search, Blob Storage, Document Intelligence, Database URL, and FastAPI config.
- **`src/database.py`**: SQLAlchemy `QueryLog` ORM table (`id`, `timestamp`, `user_query`, `bot_response`, `retrieved_sources`, `latency_ms`, `tokens_used`, `status`). Portable between SQLite and Azure PostgreSQL via `DATABASE_URL`.
- **`src/logger.py`**: Timestamped file handler (`logs/azure_YYYY-MM-DD_HH-MM-SS.log`) + stream handler + `log_query_to_db()`.
- **`src/ingestion.py`**: Uploads `.md`/`.pdf` to Azure Blob Storage, extracts text via `pypdf` with automatic **Azure AI Document Intelligence (`prebuilt-read`)** fallback, chunks with `(900, 150)` overlap, creates deterministic MD5 IDs, embeds via `text-embedding-3-small`, and batch-uploads to Azure AI Search.
- **`src/rag_engine.py`**: Runs **Hybrid Search** (`search_text` + `VectorizedQuery` on `content_vector`) in Azure AI Search, builds grounded context, calls `gpt-4.1-mini` (`temperature=0.2`), measures `latency_ms` & `tokens_used`, and logs to Dual Logger.
- **`src/main.py`**: FastAPI service exposing `GET /health`, `POST /query`, and `GET /logs`.
- **`src/frontend.py`**: Streamlit UI communicating with FastAPI over HTTP REST, displaying chat responses with citations, latency/token metrics, and a live telemetry dashboard.
- **`tests/test_api.py` & `.github/workflows/ci-cd.yml`**: `TestClient` tests for `/health` and `/logs` triggered automatically on `push`/`pull_request` to `main`, followed by Azure Web App deployment.

---

## 5. Real-World Debugging & Lessons Learned (Great for Interviews!)

1. **404 `DeploymentNotFound` Across Azure Resources:**
   - *Issue:* Ingestion failed with `404 DeploymentNotFound` on `text-embedding-3-small`.
   - *Root Cause:* `.env` pointed to `az-openai-pune-metro.openai.azure.com`, whereas the models were deployed in Microsoft Foundry (`tejashripatil434-5109-resource.services.ai.azure.com`).
   - *Lesson:* Models under the same Microsoft Foundry resource share the **same base endpoint and API key** (always use the base URL without `/openai/v1/responses` for the `AzureOpenAI` Python SDK).

2. **Image-Based / Scanned PDFs Returning Empty Text:**
   - *Issue:* `WebPdf_Pune-Metro-Commuter-Guide.pdf` (~11.6 MB) returned empty text in `pypdf`.
   - *Root Cause:* Graphic/scanned PDFs have no embedded text layer.
   - *Solution:* Integrated **Azure AI Document Intelligence (`prebuilt-read`, Standard S0)** as an automatic OCR fallback, successfully extracting 35 chunks. (Also learned Free F0 tier has a 4 MB / 2-page limit, whereas Standard S0 handles up to 500 MB.)

3. **Python Package Imports (`python -m` vs `py .\src\file.py`):**
   - *Issue:* Running `py .\src\ingestion.py` directly failed with `ModuleNotFoundError: No module named 'src'`.
   - *Solution:* Added `pyproject.toml` and installed locally in editable mode (`pip install -e .`), allowing scripts to run cleanly from anywhere.

4. **Connection String Typo & Decoupled Local Ports:**
   - Fixed `DefaultEndpointsPro` → `DefaultEndpointsProtocol=https` in `.env`.
   - Learned `WinError 10061` occurs when Streamlit runs without the FastAPI server running simultaneously on port `8000`.

---

## 6. Top Interview Questions & Answers (Project-Specific)

### Q1: Walk me through your Pune Metro RAG project architecture.
> **Answer:** It's a 100% Azure-native RAG application for Pune Metro commuters covering the Purple, Aqua, and Pink Lines. During ingestion (`src/ingestion.py`), raw `.md` and `.pdf` documents are uploaded to **Azure Blob Storage**. Text is extracted using `pypdf` with an automatic **Azure AI Document Intelligence** OCR fallback for scanned PDFs, split into overlapping chunks (900 chars, 150 overlap), embedded using **Azure OpenAI `text-embedding-3-small`**, and indexed into **Azure AI Search** (HNSW). At query time, a **Streamlit** UI calls a **FastAPI** backend, which executes **Hybrid Search** in Azure AI Search, augments a prompt for **`gpt-4.1-mini`**, and logs every query, source, latency, and token count to both a timestamped log file and a SQL database (**SQLAlchemy → Azure PostgreSQL**).

### Q2: Why did you use Hybrid Search instead of pure Vector Search in Azure AI Search?
> **Answer:** Pure vector search captures semantic meaning well, but can miss exact station names, route numbers, or phone numbers (like `"Wipro Circle"`, `"Line 3"`, or `"+91 94201 01990"`). Combining `search_text` (BM25 keyword matching) with `VectorizedQuery` (HNSW semantic similarity) gives us **Hybrid Search**, delivering higher recall and precision for transit queries.

### Q3: How did you handle scanned/image-based PDFs during ingestion?
> **Answer:** `WebPdf_Pune-Metro-Commuter-Guide.pdf` was an 11.6 MB image-based brochure with no selectable text layer, so `pypdf` returned empty text. I added an automatic fallback to **Azure AI Document Intelligence (`prebuilt-read`)**, which OCR'd the entire PDF in the cloud and generated 35 clean chunks.

### Q4: Why do you use overlapping chunks (`chunk_size=900, overlap=150`) and deterministic MD5 IDs?
> **Answer:** A 150-character overlap preserves context across chunk boundaries so rules or station lists aren't cut in half. Deterministic MD5 IDs (`hashlib.md5(f"{filename}_{idx}")`) make ingestion **idempotent**—re-running `ingestion.py` updates existing documents in Azure AI Search instead of creating duplicates.

### Q5: What is HNSW in Azure AI Search?
> **Answer:** HNSW (**Hierarchical Navigable Small World**) is an Approximate Nearest Neighbor (ANN) graph algorithm for fast vector search. It finds the top-k closest embeddings in milliseconds without brute-forcing every vector in the index.

### Q6: Why put a FastAPI wrapper between Streamlit and the RAG engine?
> **Answer:** Decoupling the UI from the AI engine is a production best practice. FastAPI provides strict Pydantic validation, OpenAPI/Swagger documentation (`/docs`), centralized dual logging, and allows any client (web, mobile, WhatsApp bot) to call the same `/query` endpoint.

### Q7: How does your logging system work locally and in Azure without code changes?
> **Answer:** `src/database.py` uses **SQLAlchemy ORM** configured by `DATABASE_URL` in `.env`. Locally it writes to `sqlite:///./logs/pune_metro_logs.db`, and in Azure production we only update that single environment variable to the **Azure Database for PostgreSQL** connection string.

### Q8: How does GitHub Actions fit into this GenAI project?
> **Answer:** Our `.github/workflows/ci-cd.yml` runs on every push/PR to `main`. The CI job installs dependencies and runs `pytest tests/` against FastAPI (`TestClient`) to catch regressions automatically before the CD job deploys the verified app to **Azure App Service**.
