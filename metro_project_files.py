"""
Pune Metro Azure RAG - Automated Project Tree & File Generator
Run: python metro_project_files.py
"""
import os
from pathlib import Path

# Directories to create
DIRECTORIES = [
    ".github/workflows",
    "data",
    "logs",
    "src",
    "tests",
]

# Empty Python files to create
EMPTY_FILES = [
    "src/__init__.py",
    "src/config.py",
    "src/database.py",
    "src/logger.py",
    "src/rag_engine.py",
    "src/ingestion.py",
    "src/main.py",
    "src/frontend.py",
    "tests/__init__.py",
    "tests/test_api.py",
    ".github/workflows/ci-cd.yml",
]

# requirements.txt
REQUIREMENTS_CONTENT = """# Azure Cloud SDKs
azure-search-documents==11.6.0b1
azure-storage-blob==12.23.0
azure-core==1.31.0
openai==1.54.3

# Web APIs & Frontend
fastapi==0.115.4
uvicorn==0.32.0
streamlit==1.39.0
requests==2.32.3
pydantic==2.9.2
pydantic-settings==2.6.1

# Database & Logging
sqlalchemy==2.0.36
psycopg2-binary==2.9.10

# Testing & Utilities
python-dotenv==1.0.1
tiktoken==0.8.0
pytest==8.3.3
httpx==0.27.2
"""

# .gitignore
GITIGNORE_CONTENT = """# Environment Variables & Secrets
.env
*.env

# Python artifacts
__pycache__/
*.py[cod]
*$py.class
*.so
.pytest_cache/

# Virtual Environment
venv/
.venv/
.venv_metro/
env/

# Runtime Logs & Databases
logs/*.log
*.db
*.sqlite3

# OS Specific
.DS_Store
Thumbs.db
"""

# .env.example
ENV_EXAMPLE_CONTENT = """# ==========================================
# Azure OpenAI Service
# ==========================================
AZURE_OPENAI_ENDPOINT=https://<your-resource-name>.openai.azure.com/
AZURE_OPENAI_API_KEY=your_azure_openai_key_here
AZURE_OPENAI_API_VERSION=2024-02-01
AZURE_OPENAI_CHAT_DEPLOYMENT=gpt-4o-mini
AZURE_OPENAI_EMBEDDING_DEPLOYMENT=text-embedding-3-small

# ==========================================
# Azure AI Search (Vector Database)
# ==========================================
AZURE_SEARCH_ENDPOINT=https://<your-search-name>.search.windows.net
AZURE_SEARCH_API_KEY=your_azure_search_admin_key_here
AZURE_SEARCH_INDEX_NAME=pune-metro-index

# ==========================================
# Database Logging (PostgreSQL / Azure SQL / SQLite)
# ==========================================
# Local fallback for development:
DATABASE_URL=sqlite:///./logs/pune_metro_logs.db
# Production Azure Database for PostgreSQL format:
# DATABASE_URL=postgresql://<user>:<password>@<host>.postgres.database.azure.com:5432/<dbname>?sslmode=require

# ==========================================
# FastAPI Server Settings
# ==========================================
API_HOST=127.0.0.1
API_PORT=8000
"""

# README.md
README_CONTENT = """# 🚇 Pune Metro AI Commuter Assistant (100% Azure Cloud RAG)

An enterprise-grade Retrieval-Augmented Generation (RAG) assistant designed for Pune Metro commuters, powered 100% by Microsoft Azure.

---

## 🌟 Key Features
- **Comprehensive Route Intelligence**: Covers Purple Line (PCMC - Swargate), Aqua Line (Vanaz - Ramwadi), and the newly operational **Pink Line (District Court to Hinjawadi Phase 3 Megapolis)**.
- **District Court Interchange Logic**: Guides commuters on switching trains between underground and elevated lines.
- **Accurate Fares & Timings**: Real-time retrieval of distance slabs, WhatsApp QR ticketing (`+91 94201 01990`), and student discounts.
- **Dual Logging System**:
  - Live local/cloud file logging: `logs/azure_YYYY-MM-DD_HH-MM-SS.log`
  - Live SQL database logging: Captures user query, retrieved context chunks, AI response, latency (ms), and token usage into Azure Database for PostgreSQL / SQLite.
- **FastAPI REST Service**: Clean API wrapper separating UI from the RAG engine.
- **Streamlit Frontend**: Interactive web interface for commuters.
- **CI/CD with GitHub Actions**: Automated test runs and cloud deployment pipelines.

---

## 🚀 Quickstart Guide

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure Environment
Copy `.env.example` to `.env` and fill in your Azure keys:
```bash
cp .env.example .env
```

### 3. Run Ingestion (Index Pune Metro Documents)
```bash
python src/ingestion.py
```

### 4. Start FastAPI Backend
```bash
uvicorn src.main:app --reload --port 8000
```

### 5. Launch Streamlit UI
```bash
streamlit run src/frontend.py
```
"""

# Pune Metro Knowledge Base Documents
DATA_ROUTES = """# Pune Metro Routes, Corridors, and Stations Guide

## Network Overview
Pune Metro consists of three key operational corridors:
1. Purple Line (Line 1): PCMC Bhavan to Swargate (~17.5 km)
2. Aqua Line (Line 2): Vanaz to Ramwadi (~15.7 km)
3. Pink Line (Line 3 / Puneri Metro): District Court to Hinjawadi Phase 3 Megapolis (~23.3 km)

---

## 1. Purple Line (Line 1: PCMC Bhavan to Swargate)
- **Route Type:** Elevated from PCMC to Range Hills; Underground from Shivajinagar to Swargate.
- **Stations:**
  1. PCMC Bhavan (Pimpri)
  2. Sant Tukaram Nagar
  3. Bhosari (Nashik Phata)
  4. Kasarwadi
  5. Phugewadi
  6. Dapodi
  7. Bopodi
  8. Khadki
  9. Range Hills
  10. Shivajinagar (Interchange with Railways & Bus Stand)
  11. District Court / Civil Court (3-Line Mega Interchange)
  12. Budhwar Peth (Kasba Peth)
  13. Mandai
  14. Swargate (Interchange with ST Bus Stand)

---

## 2. Aqua Line (Line 2: Vanaz to Ramwadi)
- **Route Type:** Fully Elevated corridor.
- **Stations:**
  1. Vanaz (Kothrud Depot)
  2. Anand Nagar
  3. Ideal Colony
  4. Nal Stop
  5. Garware College
  6. Deccan Gymkhana
  7. Chhatrapati Sambhaji Udyan
  8. PMC (Pune Municipal Corporation)
  9. District Court / Civil Court (3-Line Mega Interchange)
  10. Mangalwar Peth (RTO)
  11. Pune Railway Station (Interchange with Central Railways)
  12. Ruby Hall Clinic
  13. Bund Garden
  14. Kalyani Nagar
  15. Ramwadi

---

## 3. Pink Line (Line 3: District Court to Hinjawadi Phase 3 Megapolis)
- **Official Name:** Line 3 (Pink Line / Puneri Metro, developed under PPP by PMRDA with Tata-Siemens).
- **Route Type:** Fully Elevated corridor connecting central Pune to Rajiv Gandhi Infotech Park.
- **Key Stations:**
  1. District Court (Central Interchange)
  2. Shivajinagar
  3. Reserve Bank of India (RBI)
  4. Agriculture College
  5. E-Square / Ganeshkhind
  6. Hare Krishna Mandir
  7. Savitribai Phule Pune University (SPPU Chowk)
  8. Chatushrungi
  9. Raj Bhavan
  10. Kasturba Vasahat
  11. Sindh Colony
  12. Sakal Nagar
  13. Baner
  14. Balewadi Phata
  15. Balewadi Stadium (Shiv Chhatrapati Sports Complex)
  16. Wakad Chowk
  17. Tathawade
  18. Hinjawadi Chowk (Wipro Circle / Shivaji Chowk)
  19. Hinjawadi Phase 1 (Infotech Park)
  20. Hinjawadi Phase 2
  21. Embassy Quadron
  22. Hinjawadi Phase 3 (Megapolis Circle)

---

## 4. Central Interchange: District Court / Civil Court Station
- **The Junction:** Connects Purple Line (underground level), Aqua Line (elevated level), and Pink Line (elevated wing).
- **Interchange Rule:** Commuters traveling between Kothrud/Ramwadi and Hinjawadi, or PCMC/Swargate to Hinjawadi, switch trains at District Court.
"""

DATA_FARES = """# Pune Metro Fares, Ticketing Options, and Discounts

## 1. Fare Structure
- **0 to 2 km:** ₹10
- **2 to 4 km:** ₹15
- **4 to 8 km:** ₹20
- **8 to 12 km:** ₹25
- **12 to 16 km:** ₹30
- **Maximum standard fare:** ₹35 - ₹40 (e.g., Vanaz to Ramwadi, PCMC to Swargate).
- **Pink Line (Hinjawadi):** Base fare ₹10; full trip District Court to Hinjawadi Phase 3 is ~₹40 to ₹45.

---

## 2. Ticketing Channels
- **WhatsApp Ticketing:** Send "Hi" to official number `+91 94201 01990`. Select route, pay via UPI, and receive instant QR code.
- **One Pune NCMC Card:** Contactless smart card offering 10% discount on weekday rides.
- **Pune Metro Mobile App:** Available on Android & iOS for digital booking and pass recharges.
- **Paper QR Tickets:** Available at station counters and TVM kiosks.

---

## 3. Special Discounts
- **Student Discount:** 30% discount on metro fares with valid student ID.
- **Weekend Discount:** 30% discount for all passengers on Saturdays and Sundays.
- **Children:** Under 3 feet (90 cm) travel free when accompanied by an adult.
"""

DATA_RULES = """# Pune Metro Timings, Rules, and Amenities

## 1. Operating Hours & Frequency
- **Operating Hours:** 06:00 AM to 10:00 PM daily.
- **Peak Hours:** 08:00 AM - 11:30 AM and 05:30 PM - 08:30 PM (Trains every 7 to 8 minutes).
- **Non-Peak Hours:** Trains run every 10 to 12 minutes.

---

## 2. Bicycle & Baggage Rules
- **Bicycles Allowed:** Personal bicycles are permitted inside coaches (designated coach with bicycle sign). No extra fee.
- **Luggage Limit:** Maximum 25 kg per passenger (dimensions: 80 cm x 50 cm x 30 cm).

---

## 3. Station Amenities & Feeder Transport
- **Accessibility:** 100% accessible with tactile tiles, lifts, escalators, and dedicated coach spaces for wheelchairs.
- **Feeder Buses:** PMPML feeder buses connect Hinjawadi Phase 1, 2, 3, Baner, and metro stations.
- **Parking:** Multi-level two-wheeler and four-wheeler parking at PCMC, Swargate, Shivajinagar, and District Court.
"""


def main():
    print("=" * 60)
    print("🚀 Initializing Pune Metro Project Structure & Files")
    print("=" * 60)

    # 1. Create directories
    for directory in DIRECTORIES:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"  [DIR]  Created: {directory}/")

    # 2. Create empty code files
    for file_path in EMPTY_FILES:
        p = Path(file_path)
        if not p.exists():
            p.touch()
            print(f"  [FILE] Created: {file_path}")
        else:
            print(f"  [FILE] Already exists: {file_path}")

    # 3. Create populated configuration and documentation files
    content_files = {
        "requirements.txt": REQUIREMENTS_CONTENT,
        ".gitignore": GITIGNORE_CONTENT,
        ".env.example": ENV_EXAMPLE_CONTENT,
        "README.md": README_CONTENT,
        "data/pune_metro_routes_and_stations.md": DATA_ROUTES,
        "data/pune_metro_fares_and_ticketing.md": DATA_FARES,
        "data/pune_metro_timings_and_rules.md": DATA_RULES,
    }

    for file_path, content in content_files.items():
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(content.strip() + "\n")
        print(f"  [DATA] Populated: {file_path}")

    print("=" * 60)
    print("SUCCESS: All folders, files, and Pune Metro data created!")
    print("=" * 60)


if __name__ == "__main__":
    main()
