# AI Customer Complaint Processing System

**Final Assessment Project — GenAI Application Development Program**

An end-to-end, production-oriented GenAI batch workflow that ingests customer complaint documents (`.txt`, `.pdf`, `.docx`), runs three independent LLM tasks per document in a parallel/sequential pipeline, and produces structured JSON outputs, professional customer emails, management summaries, and a consolidated CSV report.

---

## Table of Contents

1. [Project Overview](#1-project-overview)
2. [Architecture](#2-architecture)
3. [Tech Stack](#3-tech-stack)
4. [Prerequisites](#4-prerequisites)
5. [Step-by-Step Installation](#5-step-by-step-installation)
6. [Configuration — LLM Provider Setup](#6-configuration--llm-provider-setup)
7. [Generating Sample Data](#7-generating-sample-data)
8. [Running the Application](#8-running-the-application)
9. [Expected Output](#9-expected-output)
10. [Project Structure](#10-project-structure)
11. [Concepts Demonstrated](#11-concepts-demonstrated)
12. [Submission Checklist](#12-submission-checklist)

---

## 1. Project Overview

### Business Scenario
An AI-powered **Customer Complaint Case Processing System** that automatically processes complaint documents from a local `data/` folder. For every document the system:

1. **Extracts** structured case information using an LLM (customer name, issue, status, escalation flag, etc.)
2. **Generates** a professional customer response email
3. **Produces** a concise internal management case summary

All three tasks use separate, clearly defined LLM calls — not one monolithic prompt — demonstrating proper workflow orchestration.

### Input → Output

```
data/complaint_001.pdf          output/structured_data/complaint_001.json
data/complaint_002.txt    →     output/customer_emails/complaint_002_email.txt
data/complaint_003.docx         output/case_summaries/complaint_003_summary.txt
...                             output/final_report.csv
```

---

## 2. Architecture

```
                    ┌──────────────────────────┐
                    │   data/  (input folder)   │
                    │  .txt | .pdf | .docx       │
                    └────────────┬─────────────┘
                                 │
                                 │  src/ingestion.py
                                 │  (pdfplumber / python-docx / built-in)
                                 ▼
                    ┌────────────────────────────┐
                    │   Raw Text Extraction       │
                    └────────────┬───────────────┘
                                 │
                                 │  src/extractor.py
                                 │  LLM Call #1 → Pydantic validation
                                 ▼
                    ┌────────────────────────────┐
                    │   ComplaintCase (Pydantic)  │
                    │   10 structured fields      │
                    └────────────┬───────────────┘
                                 │
                    ┌────────────┴────────────────┐
                    │   asyncio.gather (PARALLEL)  │
                    │                              │
         ┌──────────▼──────────┐   ┌──────────────▼──────────┐
         │  Customer Email Gen  │   │  Management Summary Gen  │
         │  src/email_gen.py    │   │  src/summary_gen.py      │
         │  LLM Call #2         │   │  LLM Call #3             │
         └──────────┬──────────┘   └──────────────┬──────────┘
                    │                              │
                    └────────────┬─────────────────┘
                                 │
                                 │  src/report.py
                                 ▼
                    ┌────────────────────────────┐
                    │   output/                   │
                    │   ├── structured_data/      │
                    │   ├── customer_emails/      │
                    │   ├── case_summaries/       │
                    │   └── final_report.csv      │
                    └────────────────────────────┘
```

**Key design decisions:**
- Steps 2 and 3 (email + summary) run **in parallel** per document using `asyncio.gather`
- Multiple documents processed concurrently via `asyncio.Semaphore`
- Three separate, purpose-built LLM calls — not one large prompt
- All LLM responses validated through Pydantic models

---

## 3. Tech Stack

| Component | Technology |
|---|---|
| Language | Python 3.10+ |
| LLM Provider | Groq (free) / Ollama (local) / OpenAI / Gemini |
| Structured Output | Pydantic v2 |
| Configuration | pydantic-settings + `.env` |
| Async HTTP | httpx |
| PDF Parsing | pdfplumber |
| DOCX Parsing | python-docx |
| PDF Generation (samples) | reportlab |
| Async Orchestration | asyncio |
| Logging | Python standard logging |
| Output | JSON, TXT, CSV |

---

## 4. Prerequisites

- **Python 3.10 or higher** — check with `python3 --version`
- **Git** — to clone/submit the repository
- **Internet connection** — for LLM API calls
- One of the following LLM providers (see Section 6):
  - **Groq** (recommended — free, fast, no credit card)
  - Ollama (local, no internet needed)
  - OpenAI or Gemini (paid)

---

## 5. Step-by-Step Installation

### Step 1 — Clone or Download the Project

```bash
git clone <your-repo-url>
cd complaint-processor
```

Or if you already have the folder:

```bash
cd path/to/complaint-processor
```

### Step 2 — Verify Python Version

```bash
python3 --version
# Should show Python 3.10 or higher
```

### Step 3 — Create a Virtual Environment

```bash
python3 -m venv venv
```

### Step 4 — Activate the Virtual Environment

**macOS / Linux:**
```bash
source venv/bin/activate
```

**Windows:**
```bash
venv\Scripts\activate
```

You should see `(venv)` at the start of your terminal prompt.

> **Important:** Every time you open a new terminal to work on this project, run the activate command again.

### Step 5 — Install Dependencies

```bash
pip install -r requirements.txt
```

This installs all required packages. Expected output ends with something like:
```
Successfully installed pydantic-2.x pydantic-settings-2.x httpx-0.x pdfplumber-0.x ...
```

### Step 6 — Create Your Environment File

```bash
cp .env.example .env
```

Now edit `.env` with your chosen LLM provider settings (see Section 6).

---

## 6. Configuration — LLM Provider Setup

Open `.env` in any text editor and fill in the values for your chosen provider.

---

### Option A — Groq (Recommended — Free, No Credit Card)

Groq offers free API access with very fast inference.

**Get your free API key:**
1. Go to **https://console.groq.com**
2. Sign up with Google/GitHub or email
3. Click **API Keys** in the left sidebar
4. Click **Create API Key** — copy the key (starts with `gsk_`)

**`.env` settings:**
```
LLM_PROVIDER=groq
LLM_MODEL=llama-3.3-70b-versatile
GROQ_API_KEY=gsk_your_key_here
```

**Free tier limits:** 100 requests/day, 30 req/min — more than enough for this project (9 docs × 3 calls = 27 requests).

---

### Option B — Ollama (Fully Local, No Internet Needed)

Ollama runs LLMs on your own machine — no API key, no internet, completely free.

**Install Ollama (macOS):**
```bash
brew install ollama
```
Or download from **https://ollama.com/download**

**Start Ollama and pull a model:**
```bash
# In one terminal — keep this running:
ollama serve

# In another terminal:
ollama pull llama3.2:1b    # 1B model — fast on CPU (~700MB)
# OR
ollama pull llama3.2       # 3B model — slower but smarter (~2GB)
```

**`.env` settings:**
```
LLM_PROVIDER=ollama
LLM_MODEL=llama3.2:1b
OLLAMA_BASE_URL=http://localhost:11434
```

> **Note:** Response time depends on your CPU. The 1B model is recommended for laptops without a GPU.

---

### Option C — OpenAI (Paid)

```bash
pip install openai
```

**`.env` settings:**
```
LLM_PROVIDER=openai
LLM_MODEL=gpt-4o-mini
OPENAI_API_KEY=sk-your_key_here
```

---

### Option D — Google Gemini

```bash
pip install google-generativeai
```

**Get a key:** https://aistudio.google.com/apikey

**`.env` settings:**
```
LLM_PROVIDER=gemini
LLM_MODEL=gemini-2.5-flash
GEMINI_API_KEY=your_key_here
```

---

## 7. Generating Sample Data

The `data/` folder already contains 5 complaint `.txt` files. To also create `.pdf` and `.docx` versions (demonstrating multi-format support), run:

```bash
python generate_sample_data.py
```

Expected output:
```
Generating multi-format sample files in data/ ...

  Created PDF : complaint_001.pdf
  Created PDF : complaint_002.pdf
  Created DOCX: complaint_003.docx
  Created DOCX: complaint_004.docx

Done. Files in data/:
  complaint_001.pdf
  complaint_001.txt
  complaint_002.pdf
  complaint_002.txt
  complaint_003.docx
  complaint_003.txt
  complaint_004.docx
  complaint_004.txt
  complaint_005.txt
```

---

## 8. Running the Application

With your virtual environment activated and `.env` configured:

```bash
python main.py
```

The pipeline will:
1. Discover all documents in `data/`
2. Extract text from each file
3. Run LLM extraction → email → summary for each document
4. Save all outputs to `output/`
5. Write `output/final_report.csv`
6. Print a processing summary

**Expected successful output:**
```
2026-12-19 15:30:00 [INFO] AI Customer Complaint Processing System
2026-12-19 15:30:00 [INFO] Provider : groq  |  Model: llama-3.3-70b-versatile
...
2026-12-19 15:30:01 [INFO] [START] complaint_001.pdf
2026-12-19 15:30:03 [INFO] [EXTRACTED] complaint_001.pdf → Priya Sharma / Billing
2026-12-19 15:30:05 [INFO] [DONE] complaint_001.pdf
...
2026-12-19 15:30:45 [INFO] PROCESSING COMPLETE
2026-12-19 15:30:45 [INFO]   Total     : 9
2026-12-19 15:30:45 [INFO]   Success   : 9
2026-12-19 15:30:45 [INFO]   Partial   : 0
2026-12-19 15:30:45 [INFO]   Failed    : 0
```

---

## 9. Expected Output

### output/structured_data/complaint_001.json
```json
{
  "customer_name": "Priya Sharma",
  "email": "priya.sharma@email.com",
  "phone": "+91-9876543210",
  "complaint_category": "Billing",
  "issue_description": "Customer was charged twice for November 2026 subscription (INR 1,499 each on Nov 5 and Nov 7). Previous support ticket HLP-98765 unresolved after 10 days.",
  "resolution_provided": "Refund of INR 1,499 to be processed within 5-7 working days",
  "is_complaint": true,
  "escalation_required": false,
  "supporting_document_available": true,
  "overall_case_status": "In Progress"
}
```

### output/customer_emails/complaint_001_email.txt
```
Subject: RE: Your Complaint — Duplicate Subscription Charge [Case CC-2026-001]

Dear Ms. Priya Sharma,

Thank you for bringing this matter to our attention. We sincerely apologise
for the inconvenience caused by the duplicate charge on your account.

We have reviewed your case (Ticket #HLP-98765) and confirmed that an erroneous
duplicate deduction of INR 1,499 was made on November 7, 2026. A full refund
has been initiated and will reflect in your account within 5–7 working days.

We have also forwarded your request for overdraft fee reimbursement to our
Accounts team, who will contact you separately.

We value your loyalty as a customer of three years and assure you that steps
are being taken to prevent this from recurring.

Warm regards,
Customer Support Team
```

### output/case_summaries/complaint_001_summary.txt
```
CASE OVERVIEW:
Customer Priya Sharma (CUST: CC-2026-001) reported a duplicate subscription
charge of INR 1,499 on November 7, 2026 for her 100 Mbps fiber plan. The
issue remained unresolved for 10 days despite a prior helpline ticket.

KEY ISSUE:
Erroneous duplicate payment triggered by a failed payment retry in the billing
system, resulting in an additional bank overdraft fee for the customer.

ACTION TAKEN:
Duplicate transaction confirmed in billing system. Refund of INR 1,499 initiated
on December 8, 2026. Overdraft reimbursement claim forwarded to Accounts.

CURRENT STATUS:
Refund in progress (5–7 working days). Overdraft claim under review.

RECOMMENDED NEXT ACTION:
Confirm refund credit with customer by December 15. Review billing retry logic
to prevent recurrence. Accounts team to process overdraft reimbursement.
```

### output/final_report.csv

| file_name | processing_status | customer_name | complaint_category | escalation_required | overall_case_status |
|---|---|---|---|---|---|
| complaint_001.pdf | success | Priya Sharma | Billing | False | In Progress |
| complaint_001.txt | success | Priya Sharma | Billing | False | In Progress |
| complaint_002.pdf | success | Rajesh Kumar Verma | Technical | True | Escalated |
| complaint_002.txt | success | Rajesh Kumar Verma | Technical | True | Escalated |
| complaint_003.docx | success | Anita Desai | Delivery | False | Open |
| complaint_003.txt | success | Anita Desai | Delivery | False | Open |
| complaint_004.docx | success | Mohammad Irfan Khan | Product Quality | False | Resolved |
| complaint_004.txt | success | Mohammad Irfan Khan | Product Quality | False | Resolved |
| complaint_005.txt | success | Sunita Raghunathan | Customer Service | True | Open |

---

## 10. Project Structure

```
complaint-processor/
│
├── data/                          ← Input complaint documents
│   ├── complaint_001.txt          Billing duplicate charge
│   ├── complaint_001.pdf          (generated by generate_sample_data.py)
│   ├── complaint_002.txt          Technical — cloud storage outage
│   ├── complaint_002.pdf
│   ├── complaint_003.txt          Delivery — lost package
│   ├── complaint_003.docx         (generated by generate_sample_data.py)
│   ├── complaint_004.txt          Product quality — defective earbuds
│   ├── complaint_004.docx
│   └── complaint_005.txt          Customer service — rude staff
│
├── output/                        ← Generated by main.py
│   ├── structured_data/           JSON files (Pydantic-validated)
│   ├── customer_emails/           TXT files (professional response emails)
│   ├── case_summaries/            TXT files (management summaries)
│   └── final_report.csv           Consolidated CSV report
│
├── src/
│   ├── __init__.py
│   ├── config.py                  pydantic-settings — reads .env
│   ├── models.py                  ComplaintCase + ProcessedDocument schemas
│   ├── ingestion.py               Multi-format document reader
│   ├── llm_client.py              LLM abstraction (Groq/OpenAI/Gemini/Ollama)
│   ├── extractor.py               Structured extraction with retry logic
│   ├── email_gen.py               Customer response email generator
│   ├── summary_gen.py             Management case summary generator
│   ├── workflow.py                Async orchestration + concurrency control
│   └── report.py                  File persistence + CSV report generation
│
├── generate_sample_data.py        Creates PDF + DOCX versions of sample data
├── main.py                        Entry point
├── processing.log                 Generated at runtime
├── requirements.txt
├── .env.example                   Template — copy to .env and fill in keys
└── README.md
```

---

## 11. Concepts Demonstrated

| Requirement | Implementation |
|---|---|
| Python | Entire codebase in Python 3.10+ |
| LLM API Integration | `src/llm_client.py` — supports Groq, OpenAI, Gemini, Ollama |
| Prompt Engineering | Dedicated, role-specific prompt templates in each processor module |
| Structured Outputs | `src/models.py` (Pydantic v2) + JSON mode in `src/extractor.py` |
| Pydantic | `ComplaintCase` with 10 typed fields + `ProcessedDocument` |
| Batch Processing | Auto-discovers all supported files in `data/` |
| Parallel Workflow | `asyncio.gather` for email + summary; `asyncio.Semaphore` for batch |
| Sequential Workflow | Extraction always completes before email/summary |
| Error Handling | Per-document try/except; retry on JSON parse failure; graceful partial results |
| Modular Code | 9-module `src/` package — each module has one responsibility |
| File Processing | `.txt` (built-in), `.pdf` (pdfplumber), `.docx` (python-docx) |
| Logging | File + console handlers; per-module loggers; `processing.log` |
| Git/GitHub | Full source committed with `.gitignore`, README, sample data |

---

## 12. Submission Checklist

Before submitting, verify the following:

### Code Quality
- [ ] `python main.py` runs without errors
- [ ] All 9 documents show `processing_status: success` in `final_report.csv`
- [ ] `output/structured_data/` contains valid JSON files
- [ ] `output/customer_emails/` contains professional email text files
- [ ] `output/case_summaries/` contains structured summary text files

### Screenshots to Take for Submission

Take the following screenshots and include them in a `screenshots/` folder or embed in your submission form:

1. **Terminal — Successful Run**
   - Run `python main.py` and screenshot the full terminal output showing `Success: 9`

2. **Output Folder Structure**
   - Run `find output -type f | sort` and screenshot the terminal, OR take a Finder/Explorer screenshot of the `output/` folder

3. **Sample Structured JSON**
   - Open `output/structured_data/complaint_001.json` and screenshot it

4. **Sample Customer Email**
   - Open `output/customer_emails/complaint_001_email.txt` and screenshot it

5. **Sample Case Summary**
   - Open `output/case_summaries/complaint_001_summary.txt` and screenshot it

6. **Final Report CSV**
   - Open `output/final_report.csv` in Excel/Numbers/VSCode and screenshot it showing all rows

7. **Project File Structure**
   - Run `find . -not -path './venv/*' -not -path './.git/*' -type f | sort` and screenshot

### Repository
- [ ] Code pushed to a **public GitHub repository**
- [ ] Repository name is descriptive (e.g., `ai-complaint-processor` or `genai-final-project`)
- [ ] `.env` is **NOT** committed (only `.env.example`)
- [ ] `venv/` is **NOT** committed (add to `.gitignore`)
- [ ] `output/` files committed as sample output evidence

### Submission
Check your program portal / email for the exact submission link. You will typically need to provide:
- GitHub repository URL
- Brief description of your approach
- Screenshots as described above

---

## Quick Reference

```bash
# First time setup
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env              # Edit .env with your GROQ_API_KEY

# Generate multi-format sample data
python generate_sample_data.py

# Run the pipeline
python main.py

# View outputs
ls output/structured_data/
ls output/customer_emails/
ls output/case_summaries/
cat output/final_report.csv
```
