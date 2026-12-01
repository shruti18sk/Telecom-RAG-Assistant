# Telecom-RAG-Assistant

A Retrieval-Augmented Generation (RAG) chatbot for telecom customer support that retrieves information from FAQs, support tickets, and a technical reference guide.

## Overview

Telecom customer queries can range from checking data balance and roaming charges to troubleshooting connectivity issues and understanding network technologies. Since relevant information is stored across different sources, retrieving from a single collection may return irrelevant results.

This project implements a routed RAG pipeline that selects the appropriate knowledge source based on the user's query, retrieves relevant information from ChromaDB, and generates a grounded response.

Greetings are handled directly, while queries unrelated to telecom support are politely declined.

## Features

- **Multi-source retrieval:** Separate vector collections for FAQs, support tickets, and a technical PDF.
- **LLM-based routing:** Selects the appropriate knowledge source for each query.
- **Grounded responses:** Generates answers using retrieved context.
- **Greeting handling:** Responds to greetings without running retrieval.
- **Out-of-scope handling:** Declines unrelated questions.
- **Streamlit chat interface:** Interactive customer-support interface.
- **Evaluation pipeline:** Benchmark generation and evaluation scripts for measuring pipeline performance.

## Screenshots

### Home Page

The main chat interface for interacting with the telecom assistant.

![Home Page](screenshots/app-home.png)

### Greetings

Greeting queries are handled directly without searching the knowledge base.

![Greetings](screenshots/greetings.png)

### Data and Roaming

Demonstrates responses to mobile-data troubleshooting and roaming-related queries.

![Data and Roaming](screenshots/data-and-roaming.png)

### Out-of-Scope Queries

Queries unrelated to telecom support are politely declined.

![Out of Scope](screenshots/out-of-scope.png)

## How It Works

The system follows a routed retrieval-augmented generation pipeline.

1. **Routing:** The LLM router classifies the query and selects the appropriate source.
2. **Retrieval:** The retriever searches the selected ChromaDB collection for relevant chunks.
3. **Generation:** The retrieved context is passed to the LLM to generate a grounded response.
4. **Interface:** The response is displayed through the Streamlit application.

| Component | Description |
|---|---|
| `router.py` | Selects the knowledge source for a query. |
| `retriever.py` | Retrieves relevant chunks from the selected collection. |
| `rag_pipeline.py` | Integrates routing, retrieval, and answer generation. |
| `app.py` | Streamlit chat interface. |

## Knowledge Sources

| Source | Collection | Content |
|---|---|---|
| FAQ | `faq` | Customer-care questions covering data, roaming, SIM, billing, voice, devices, and accounts. |
| Support Tickets | `tickets` | Resolved and escalated support tickets containing descriptions and resolutions. |
| Technical Guide | `telecom_pdf` | Technical reference covering mobile networks, troubleshooting, data plans, roaming, SIM, VoLTE, billing, and fraud prevention. |

Each knowledge source is indexed independently using its own indexing script.

## Tech Stack

- Python
- Streamlit
- ChromaDB
- uv

## Project Structure

```text
Telecom-RAG-Assistant/
├── chroma_store/
├── database/
│   ├── faq.csv
│   ├── telecom_guide.pdf
│   └── tickets.db
├── evaluation/
│   ├── eval_generated_50.json
│   └── pipeline_cache.json
├── screenshots/
│   ├── app-home.png
│   ├── data-and-roaming.png
│   ├── greetings.png
│   └── out-of-scope.png
├── app.py
├── build_benchmark.py
├── evaluate.py
├── indexing_faq.py
├── indexing_pdf.py
├── indexing_tickets.py
├── main.py
├── rag_pipeline.py
├── retriever.py
├── router.py
├── .env.example
├── .gitignore
├── pyproject.toml
└── uv.lock
```

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/shruti18sk/Telecom-RAG-Assistant.git
cd Telecom-RAG-Assistant
```

### 2. Install dependencies

```bash
uv sync
```

### 3. Configure environment variables

Copy `.env.example` to `.env`.

```bash
cp .env.example .env
```

On Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Add the required API key(s) and configuration values to `.env`.

### 4. Build the vector indexes

```bash
uv run python indexing_faq.py
uv run python indexing_tickets.py
uv run python indexing_pdf.py
```

This creates the local ChromaDB collections in `chroma_store/`.

### 5. Run the application

```bash
uv run streamlit run app.py
```

Open the URL displayed in the terminal, typically:

`http://localhost:8501`

## Evaluation

The project includes a benchmark generation script and an evaluation pipeline for measuring routing and retrieval performance.

### Evaluation Metrics

| Metric | Description |
|---|---|
| Router Accuracy | Measures whether the router selects the correct knowledge source. |
| Retrieval Hit@k | Measures whether the relevant document appears among the top-k retrieved results. |
| MRR | Measures the ranking position of the relevant document. |
| Answer Quality | Evaluates generated responses against reference answers. |
| Faithfulness | Evaluates whether the generated answer is supported by the retrieved context. |

Metrics can be evaluated overall and separately across the FAQ, tickets, and technical PDF collections.

### Running Evaluation

Ensure that the vector indexes have been built first.

Build or refresh the benchmark:

```bash
uv run python build_benchmark.py
```

Run the evaluation:

```bash
uv run python evaluate.py
```

The evaluation scripts measure the pipeline's performance across routing, retrieval, and answer generation.

## Example Questions

| Question | Expected Source |
|---|---|
| How do I check my data balance? | FAQ |
| What are the roaming charges in the EU? | FAQ |
| Why was I charged twice for my monthly plan? | Tickets |
| My internet stopped working after I switched to 4G. | Tickets |
| What is the difference between eSIM and iSIM? | Technical PDF |
| What speeds does 4G LTE offer? | Technical PDF |
| Hi | Greeting |
| What is the capital of France? | Out of Scope |

## Limitations & Future Work

- Limited conversational memory for follow-up questions.
- Occasional response-formatting issues.
- Hybrid retrieval combining keyword and vector search.
- Re-ranking retrieved documents.
- Conversation memory for contextual follow-up queries.
- Source citations displayed with generated answers.
- Automated evaluation integrated into CI.
- Deployment using Streamlit Community Cloud or Docker.

## Author

Shruti

[GitHub](https://github.com/shruti18sk)
