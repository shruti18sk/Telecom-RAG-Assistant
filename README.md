
# Telecom RAG Assistant

<p align="center">
  <strong>A Retrieval-Augmented Generation assistant for telecom customer support.</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.12-blue?style=flat-square" />
  <img src="https://img.shields.io/badge/Streamlit-Application-red?style=flat-square" />
  <img src="https://img.shields.io/badge/ChromaDB-Vector%20Database-green?style=flat-square" />
  <img src="https://img.shields.io/badge/uv-Package%20Manager-purple?style=flat-square" />
</p>

---

## About

Telecom RAG Assistant is a domain-specific question-answering application designed for telecom customer support. It retrieves relevant information from FAQs, historical support tickets, and a technical PDF guide to generate context-grounded responses.

The system uses query routing to select the appropriate knowledge source, retrieves relevant information from ChromaDB, and generates responses through a RAG pipeline. It also handles greetings and out-of-scope queries separately.

## Contents

- [Screenshots](#screenshots)
- [Architecture](#architecture)
- [Knowledge Sources](#knowledge-sources)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Pipeline Components](#pipeline-components)
- [Installation](#installation)
- [Evaluation](#evaluation)
- [Example Queries](#example-queries)
- [Future Improvements](#future-improvements)

---

## Screenshots

### Application Interface

The main chat interface for interacting with the telecom assistant.

![Home Page](screenshots/app-home.png)

### Greeting Handling

Greeting queries are handled directly without searching the knowledge base.

![Greetings](screenshots/greetings.png)

### Data and Roaming Queries

Responses to mobile-data and roaming-related queries using retrieved information.

![Data and Roaming](screenshots/data-and-roaming.png)

### Out-of-Scope Handling

Queries unrelated to telecom support are handled separately.

![Out of Scope](screenshots/out-of-scope.png)

---

## Architecture

The application follows a retrieval-based pipeline that routes queries, retrieves relevant information, and generates responses based on the selected knowledge source.

```mermaid
flowchart TD
    A[User Query] --> B[Router]

    B --> C{Query Classification}

    C -->|FAQ| D[FAQ Collection]
    C -->|Tickets| E[Ticket Collection]
    C -->|Technical| F[PDF Collection]
    C -->|Greeting| G[Direct Response]
    C -->|Out of Scope| H[Guard Response]

    D --> I[Retriever]
    E --> I
    F --> I

    I --> J[RAG Pipeline]
    J --> K[Generated Answer]
```

---

## Knowledge Sources

| Source | Description | Storage |
|---|---|---|
| FAQ | Common telecom questions and answers | CSV |
| Support Tickets | Historical customer support cases | SQLite |
| Technical Guide | Telecom technical documentation | PDF |

The knowledge sources are indexed into separate ChromaDB collections to support retrieval based on the routed query.

---

## Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core application and pipeline |
| Streamlit | User interface |
| ChromaDB | Vector storage and retrieval |
| uv | Dependency and environment management |

---

## Project Structure

```text
Telecom-RAG-Assistant/
│
├── app.py
├── main.py
├── router.py
├── retriever.py
├── rag_pipeline.py
│
├── indexing_faq.py
├── indexing_tickets.py
├── indexing_pdf.py
│
├── build_benchmark.py
├── evaluate.py
│
├── database/
│   ├── faq.csv
│   ├── tickets.db
│   └── telecom_guide.pdf
│
├── evaluation/
│   ├── eval_generated_50.json
│   └── pipeline_cache.json
│
├── screenshots/
│   ├── app-home.png
│   ├── greetings.png
│   ├── data-and-roaming.png
│   └── out-of-scope.png
│
├── .env.example
├── .gitignore
├── pyproject.toml
└── uv.lock
```

---

## Pipeline Components

### 1. Query Router

Classifies incoming queries and routes them to the relevant knowledge source.

### 2. Retriever

Retrieves relevant information from the selected ChromaDB collection.

The collections include:

- `faq`
- `tickets`
- `telecom_pdf`

### 3. RAG Pipeline

Combines the retrieved context with the user query to generate a context-grounded response.

### 4. Indexing Scripts

Each knowledge source has a separate indexing script:

| Script | Source |
|---|---|
| `indexing_faq.py` | FAQ dataset |
| `indexing_tickets.py` | Support tickets |
| `indexing_pdf.py` | Technical PDF |

### 5. Query Handling

The system handles different query types through separate paths:

- Knowledge-based queries use routing and retrieval.
- Greetings are handled directly.
- Out-of-scope queries are handled through a guard response.

---

## Installation

### Clone the Repository

```bash
git clone https://github.com/shruti18sk/Telecom-RAG-Assistant.git

cd Telecom-RAG-Assistant
```

### Install Dependencies

```bash
uv sync
```

### Configure Environment Variables

Create a `.env` file using `.env.example` and configure the required environment variables.

### Index the Knowledge Sources

```bash
uv run python indexing_faq.py

uv run python indexing_tickets.py

uv run python indexing_pdf.py
```

### Run the Application

```bash
uv run streamlit run app.py
```

---

## Evaluation

The project includes benchmark generation and evaluation scripts for assessing the RAG pipeline.

### Evaluation Metrics

| Metric | Description |
|---|---|
| Router Accuracy | Measures correct query routing |
| Retrieval Hit@k | Measures whether relevant information is retrieved within the top-k results |
| Answer Quality | Evaluates the relevance and correctness of generated responses |
| Faithfulness | Evaluates whether generated answers are grounded in retrieved context |

### Generate Benchmark

```bash
uv run python build_benchmark.py
```

### Run Evaluation

```bash
uv run python evaluate.py
```

---

## Example Queries

### FAQ

- How can I check my data balance?
- Does my plan include EU roaming?

### Support Tickets

- I was charged twice for my monthly bill.
- My internet stopped working after switching to 4G.

### Technical Guide

- What is the difference between eSIM and iSIM?
- What are the speed characteristics of 4G LTE?

### Greeting

- Hi

### Out-of-Scope

- What is the capital of France?

---

## Future Improvements

- Hybrid retrieval
- Reranking
- Conversational memory
- Source citations
- Automated evaluation in CI
- Deployment

---

## Author

**Shruti Singh Kushwah**

[GitHub Profile](https://github.com/shruti18sk)


