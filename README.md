# Telecom-RAG-Assistant

\<p align="center">   \<img src="[https://img.shields.io/badge/Python-3776AB?style=flat&logo=python&logoColor=white](https://img.shields.io/badge/Python-3776AB?style=flat\&logo=python\&logoColor=white)" alt="Python"/>   \<img src="[https://img.shields.io/badge/Streamlit-FF4B4B?style=flat&logo=streamlit&logoColor=white](https://img.shields.io/badge/Streamlit-FF4B4B?style=flat\&logo=streamlit\&logoColor=white)" alt="Streamlit"/>   \<img src="[https://img.shields.io/badge/ChromaDB-Vector%20Database-blueviolet?style=flat](https://img.shields.io/badge/ChromaDB-Vector%20Database-blueviolet?style=flat)" alt="ChromaDB"/>   \<img src="[https://img.shields.io/badge/uv-Package%20Manager-purple?style=flat](https://img.shields.io/badge/uv-Package%20Manager-purple?style=flat)" alt="uv"/> \</p>

\<p align="center">   A Retrieval-Augmented Generation chatbot for telecom customer support. \</p>

---

## Overview

Telecom customer queries range from checking data balance and roaming charges to troubleshooting connectivity issues and understanding network technologies. Since information is spread across different sources, retrieving from a single collection can return irrelevant results.

This project implements a routed RAG pipeline that selects the appropriate knowledge source based on the user's query, retrieves relevant information from ChromaDB, and generates a grounded response.

- Multi-source knowledge retrieval
- LLM-based query routing
- Context-grounded responses
- Greeting and out-of-scope handling
- Benchmark-based evaluation

---

## Table of Contents

\<details open>
\<summary>\<strong>Explore Sections\</strong>\</summary>

- [Screenshots](#screenshots)
- [How It Works](#how-it-works)
- [Knowledge Sources](#knowledge-sources)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
- [Evaluation](#evaluation)
- [Example Queries](#example-queries)
- [Limitations & Future Work](#limitations--future-work)

\</details>

---

## Screenshots

\<details open>
\<summary>\<strong>Home Page\</strong>\</summary>

The main chat interface for interacting with the telecom assistant.



\</details>

\<details>
\<summary>\<strong>Greetings\</strong>\</summary>

Greeting queries are handled directly without searching the knowledge base.



\</details>

\<details>
\<summary>\<strong>Data and Roaming\</strong>\</summary>

Demonstrates responses to mobile-data troubleshooting and roaming-related queries.



\</details>

\<details>
\<summary>\<strong>Out-of-Scope Queries\</strong>\</summary>

Queries unrelated to telecom support are politely declined.



\</details>

---

## How It Works

The system follows a routed retrieval-augmented generation pipeline.

```mermaid
flowchart TD
    A[User Query] --> B{LLM Router}
    B -->|Greeting| C[Direct Response]
    B -->|Out of Scope| D[Polite Decline]
    B -->|FAQ| E[FAQ Collection]
    B -->|Tickets| F[Ticket Collection]
    B -->|Technical| G[PDF Collection]
    E --> H[Retriever]
    F --> H
    G --> H
    H --> I[RAG Pipeline]
    I --> J[LLM Response]
    J --> K[Streamlit Chat UI]
```

\<details>
\<summary>\<strong>Pipeline Components\</strong>\</summary>

| Component         | Description                                             |
| ----------------- | ------------------------------------------------------- |
| `router.py`       | Selects the appropriate knowledge source.               |
| `retriever.py`    | Retrieves relevant chunks from the selected collection. |
| `rag_pipeline.py` | Integrates routing, retrieval, and answer generation.   |
| `app.py`          | Streamlit chat interface.                               |

\</details>

---

## Knowledge Sources

| Source          | Collection    | Content                                                                                                                             |
| --------------- | ------------- | ----------------------------------------------------------------------------------------------------------------------------------- |
| FAQ             | `faq`         | Data, roaming, SIM, billing, voice, devices, and account-related questions.                                                         |
| Support Tickets | `tickets`     | Resolved and escalated support cases containing descriptions and resolutions.                                                       |
| Technical Guide | `telecom_pdf` | Technical reference covering network technologies, troubleshooting, data plans, roaming, SIM, VoLTE, billing, and fraud prevention. |

Each source is indexed independently using its own indexing script.

---

## Tech Stack

| Technology | Purpose               |
| ---------- | --------------------- |
| Python     | Programming language  |
| Streamlit  | User interface        |
| ChromaDB   | Vector database       |
| uv         | Dependency management |

---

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

---

## Getting Started

\<details open>
\<summary>\<strong>Step 1 — Clone the Repository\</strong>\</summary>

```bash
git clone https://github.com/shruti18sk/Telecom-RAG-Assistant.git
cd Telecom-RAG-Assistant
```

\</details>

\<details>
\<summary>\<strong>Step 2 — Install Dependencies\</strong>\</summary>

```bash
uv sync
```

\</details>

\<details>
\<summary>\<strong>Step 3 — Configure Environment\</strong>\</summary>

Create your `.env` file using the example:

```bash
cp .env.example .env
```

Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Add the required API key(s) and configuration values to `.env`.

\</details>

\<details>
\<summary>\<strong>Step 4 — Build the Vector Indexes\</strong>\</summary>

```bash
uv run python indexing_faq.py
uv run python indexing_tickets.py
uv run python indexing_pdf.py
```

This creates the local ChromaDB collections in `chroma_store/`.

\</details>

\<details>
\<summary>\<strong>Step 5 — Launch the Application\</strong>\</summary>

```bash
uv run streamlit run app.py
```

Open the URL displayed in the terminal, typically:

[http://localhost:8501](http://localhost:8501)

\</details>

---

## Evaluation

The project includes a benchmark generation script and evaluation pipeline to assess routing, retrieval, and response generation.

\<details open>
\<summary>\<strong>Evaluation Metrics\</strong>\</summary>

| Metric           | Description                                                                       |
| ---------------- | --------------------------------------------------------------------------------- |
| Router Accuracy  | Measures whether the router selects the correct knowledge source.                 |
| Retrieval Hit\@k | Measures whether the relevant document appears among the top-k retrieved results. |
| MRR              | Measures the ranking position of the relevant document.                           |
| Answer Quality   | Evaluates generated responses against reference answers.                          |
| Faithfulness     | Evaluates whether generated answers are supported by retrieved context.           |

\</details>

\<details>
\<summary>\<strong>Run the Evaluation\</strong>\</summary>

**1. Ensure the vector indexes exist**

```bash
uv run python indexing_faq.py
uv run python indexing_tickets.py
uv run python indexing_pdf.py
```

**2. Build or refresh the benchmark**

```bash
uv run python build_benchmark.py
```

**3. Run the evaluation**

```bash
uv run python evaluate.py
```

\</details>

---

## Example Queries

\<details>
\<summary>\<strong>FAQ Queries\</strong>\</summary>

- How do I check my data balance?
- What are the roaming charges in the EU?

\</details>

\<details>
\<summary>\<strong>Support Ticket Queries\</strong>\</summary>

- Why was I charged twice for my monthly plan?
- My internet stopped working after I switched to 4G.

\</details>

\<details>
\<summary>\<strong>Technical Queries\</strong>\</summary>

- What is the difference between eSIM and iSIM?
- What speeds does 4G LTE offer?

\</details>

\<details>
\<summary>\<strong>Other Queries\</strong>\</summary>

- `Hi` — handled as a greeting.
- `What is the capital of France?` — declined as out of scope.

\</details>

---

## Limitations & Future Work

- Limited conversational memory for follow-up questions.
- Occasional response-formatting issues.
- Hybrid retrieval combining keyword and vector search.
- Re-ranking retrieved documents.
- Conversation memory for contextual follow-up queries.
- Source citations displayed with generated answers.
- Automated evaluation integrated into CI.
- Deployment using Streamlit Community Cloud or Docker.

---

## Author

**Shruti**

[GitHub Profile](https://github.com/shruti18sk)

