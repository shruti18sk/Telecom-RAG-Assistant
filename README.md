
# Telecom RAG Assistant

A Retrieval-Augmented Generation (RAG) assistant for telecom customer support, using FAQ data, support tickets, and a technical guide to provide relevant answers.

![Python](https://img.shields.io/badge/Python-3.12-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-App-red)
![ChromaDB](https://img.shields.io/badge/ChromaDB-Vector%20Database-green)
![uv](https://img.shields.io/badge/uv-Package%20Manager-purple)

## Overview

Telecom RAG Assistant is a domain-specific question-answering system that retrieves information from multiple telecom knowledge sources and generates context-grounded responses.

The system routes user queries to the appropriate knowledge source, retrieves relevant information, and generates answers using a RAG pipeline.

## Screenshots

### Home Page

The main chat interface for interacting with the telecom assistant.

![Home Page](screenshots/app-home.png)

---

### Greetings

Greeting queries are handled directly without searching the knowledge base.

![Greetings](screenshots/greetings.png)

---

### Data and Roaming

Demonstrates responses to mobile-data troubleshooting and roaming-related queries.

![Data and Roaming](screenshots/data-and-roaming.png)

---

### Out-of-Scope Queries

Queries unrelated to telecom support are politely declined.

![Out of Scope](screenshots/out-of-scope.png)

---

## Architecture

```mermaid
flowchart TD
    A[User Query] --> B[Router]
    B --> C{Query Type}
    C -->|FAQ| D[FAQ Collection]
    C -->|Tickets| E[Ticket Collection]
    C -->|Technical Guide| F[PDF Collection]
    C -->|Greeting| G[Direct Response]
    C -->|Out of Scope| H[Guard Response]
    D --> I[Retriever]
    E --> I
    F --> I
    I --> J[RAG Pipeline]
    J --> K[Generated Answer]
```

## Knowledge Sources

<details>
<summary><strong>FAQ Dataset</strong></summary>

Structured FAQ data covering common telecom customer queries.

- Data balance
- Roaming
- General telecom services

</details>

<details>
<summary><strong>Support Tickets</strong></summary>

Historical customer support tickets stored in a database to retrieve relevant troubleshooting cases.

- Billing issues
- Connectivity problems
- Mobile network troubleshooting

</details>

<details>
<summary><strong>Technical Guide</strong></summary>

A telecom technical guide in PDF format used as a source for technical questions.

- eSIM and iSIM
- Network technologies
- Technical information

</details>

## Tech Stack

- Python
- Streamlit
- ChromaDB
- uv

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

## Pipeline Components

<details>
<summary><strong>Query Router</strong></summary>

Routes user queries to the appropriate knowledge source based on the query type.

</details>

<details>
<summary><strong>Retriever</strong></summary>

Retrieves relevant chunks from the selected ChromaDB collection.

Collections:

- `faq`
- `tickets`
- `telecom_pdf`

</details>

<details>
<summary><strong>RAG Pipeline</strong></summary>

Combines retrieved context with the user query to generate a context-grounded response.

</details>

<details>
<summary><strong>Indexing</strong></summary>

Separate indexing scripts process and store data from the FAQ dataset, support tickets, and technical PDF.

- `indexing_faq.py`
- `indexing_tickets.py`
- `indexing_pdf.py`

</details>

<details>
<summary><strong>Evaluation</strong></summary>

The project includes scripts for benchmark generation and pipeline evaluation.

- `build_benchmark.py`
- `evaluate.py`

</details>

## Setup and Installation

### 1. Clone the Repository

```bash
git clone https://github.com/shruti18sk/Telecom-RAG-Assistant.git
cd Telecom-RAG-Assistant
```

### 2. Install Dependencies

```bash
uv sync
```

### 3. Configure Environment Variables

Create a `.env` file using `.env.example` and add the required environment variables.

### 4. Build the Knowledge Base

Run the indexing scripts:

```bash
uv run python indexing_faq.py
uv run python indexing_tickets.py
uv run python indexing_pdf.py
```

### 5. Run the Application

```bash
uv run streamlit run app.py
```

## Evaluation

The project includes benchmark generation and evaluation scripts to assess different components of the RAG pipeline.

<details>
<summary><strong>Evaluation Metrics</strong></summary>

- **Router Accuracy:** Measures whether queries are routed to the correct knowledge source.
- **Retrieval Hit@k:** Measures whether relevant information appears among the retrieved results.
- **Answer Quality:** Evaluates the relevance and correctness of generated responses.
- **Faithfulness:** Evaluates whether generated answers are grounded in the retrieved context.

</details>

<details>
<summary><strong>Run Evaluation</strong></summary>

Generate the benchmark:

```bash
uv run python build_benchmark.py
```

Run evaluation:

```bash
uv run python evaluate.py
```

</details>

## Example Queries

<details>
<summary><strong>FAQ Queries</strong></summary>

- How can I check my data balance?
- Does my plan include EU roaming?

</details>

<details>
<summary><strong>Support Ticket Queries</strong></summary>

- I was charged twice for my monthly bill.
- My internet stopped working after switching to 4G.

</details>

<details>
<summary><strong>Technical Guide Queries</strong></summary>

- What is the difference between eSIM and iSIM?
- What are the speed characteristics of 4G LTE?

</details>

<details>
<summary><strong>Greeting</strong></summary>

- Hi

</details>

<details>
<summary><strong>Out-of-Scope Query</strong></summary>

- What is the capital of France?

</details>

## Future Improvements

- Hybrid retrieval
- Reranking
- Conversational memory
- Source citations
- Automated evaluation in CI
- Deployment

## Author

**Shruti Singh Kushwah**

[GitHub](https://github.com/shruti18sk)

