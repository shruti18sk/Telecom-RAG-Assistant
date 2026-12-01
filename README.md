
# Telecom RAG Assistant

<p align="center">
  <img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white" />
  <img src="https://img.shields.io/badge/ChromaDB-5E5E5E?style=for-the-badge" />
  <img src="https://img.shields.io/badge/uv-DE5FE9?style=for-the-badge" />
</p>

<p align="center">
  <strong>A multi-source Retrieval-Augmented Generation system for telecom customer support.</strong>
</p>

---

## Overview

Telecom RAG Assistant is a domain-specific question-answering application built to answer telecom-related customer queries using multiple knowledge sources.

Instead of relying on a single document or dataset, the system routes incoming queries to the appropriate knowledge source, retrieves relevant information, and generates responses using a Retrieval-Augmented Generation (RAG) pipeline.

The application supports three knowledge sources:

- **FAQ Dataset:** Structured frequently asked questions.
- **Support Tickets:** Historical customer support cases stored in a database.
- **Technical Guide:** Telecom-related technical documentation in PDF format.

It also handles greetings separately and prevents unrelated queries from being processed as telecom support questions.

---

## Contents

- [Screenshots](#screenshots)
- [System Architecture](#system-architecture)
- [How It Works](#how-it-works)
- [Knowledge Sources](#knowledge-sources)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Implementation](#implementation)
- [Installation and Setup](#installation-and-setup)
- [Evaluation](#evaluation)
- [Example Queries](#example-queries)
- [Future Improvements](#future-improvements)
- [Author](#author)

---

# Screenshots

## Chat Interface

The main application interface for submitting queries and receiving responses from the telecom assistant.

![Application Home](screenshots/app-home.png)

---

## Greeting Handling

Greeting queries are handled directly without performing knowledge-base retrieval.

![Greeting Handling](screenshots/greetings.png)

---

## Data and Roaming

Demonstrates telecom-related queries involving mobile data and roaming information.

![Data and Roaming](screenshots/data-and-roaming.png)

---

## Out-of-Scope Handling

Queries outside the telecom support domain are handled separately instead of being processed through the knowledge sources.

![Out of Scope](screenshots/out-of-scope.png)

---

# System Architecture

The system uses a routing-based RAG architecture. Incoming queries are classified and directed towards the appropriate knowledge source before retrieval and response generation.

```mermaid
flowchart TD

    A["User Query"]:::input --> B["Query Router"]:::router

    B --> C{"Query Type"}:::decision

    C -->|FAQ| D["FAQ Collection"]:::database
    C -->|Support Ticket| E["Tickets Collection"]:::database
    C -->|Technical Question| F["PDF Collection"]:::database

    C -->|Greeting| G["Direct Greeting Response"]:::special
    C -->|Out of Scope| H["Guard Response"]:::special

    D --> I["Retriever"]:::retrieval
    E --> I
    F --> I

    I --> J["RAG Pipeline"]:::pipeline
    J --> K["Generated Answer"]:::output

    classDef input fill:#DBEAFE,stroke:#2563EB,color:#1E3A8A
    classDef router fill:#F3E8FF,stroke:#9333EA,color:#581C87
    classDef decision fill:#FEF3C7,stroke:#D97706,color:#92400E
    classDef database fill:#D1FAE5,stroke:#059669,color:#064E3B
    classDef retrieval fill:#CFFAFE,stroke:#0891B2,color:#164E63
    classDef pipeline fill:#FFE4E6,stroke:#E11D48,color:#881337
    classDef output fill:#DCFCE7,stroke:#16A34A,color:#14532D
    classDef special fill:#E5E7EB,stroke:#6B7280,color:#1F2937
```

---

# How It Works

### 1. Query Input

The user submits a question through the Streamlit chat interface.

The query is passed to the application for processing.

### 2. Query Routing

The router determines the appropriate handling path based on the incoming query.

| Query Category | Processing Path |
|---|---|
| FAQ | FAQ knowledge base |
| Support Ticket | Ticket knowledge base |
| Technical Question | PDF knowledge base |
| Greeting | Direct response |
| Out-of-Scope | Guard response |

### 3. Information Retrieval

The retriever searches the selected ChromaDB collection for relevant information related to the user query.

The retrieval process operates on the collection selected by the router rather than searching every knowledge source for each query.

### 4. Context Processing

The retrieved information is passed to the RAG pipeline as context for answer generation.

### 5. Response Generation

The pipeline generates a response using the retrieved context to answer the user query.

### 6. Special Query Handling

Greetings and out-of-scope queries follow separate handling paths without using the standard knowledge retrieval pipeline.

---

# Knowledge Sources

The system uses three separate knowledge sources, each indexed into its corresponding ChromaDB collection.

## FAQ Dataset

<kbd>Structured Knowledge</kbd>

The FAQ dataset provides structured answers to frequently asked telecom questions.

| Source | Format | Collection |
|---|---|---|
| FAQ Dataset | CSV | `faq` |

This knowledge source is intended for commonly asked questions such as data balance, roaming and other telecom-related information.

---

## Support Tickets

<kbd>Historical Support Data</kbd>

Historical support tickets provide examples of previously encountered customer problems and their corresponding support information.

| Source | Format | Collection |
|---|---|---|
| Support Tickets | SQLite Database | `tickets` |

This source allows the system to retrieve relevant information from previous customer support cases for troubleshooting-related queries.

---

## Technical Guide

<kbd>Document Retrieval</kbd>

The technical guide contains telecom-related documentation in PDF format.

| Source | Format | Collection |
|---|---|---|
| Telecom Guide | PDF | `telecom_pdf` |

The PDF knowledge source is used for technical questions that require information from the documentation.

---

# Tech Stack

<table>
<tr>
<td align="center" width="180">

<strong>Python</strong>

</td>
<td>

Core application logic, routing, retrieval and pipeline implementation.

</td>
</tr>

<tr>
<td align="center">

<strong>Streamlit</strong>

</td>
<td>

Interactive web interface for submitting queries and displaying responses.

</td>
</tr>

<tr>
<td align="center">

<strong>ChromaDB</strong>

</td>
<td>

Vector database used to store and retrieve indexed knowledge.

</td>
</tr>

<tr>
<td align="center">

<strong>uv</strong>

</td>
<td>

Dependency management and project environment setup.

</td>
</tr>

</table>

---

# Project Structure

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

# Implementation

## Query Router

The router determines which knowledge source should be used to handle a query.

It separates FAQ queries, troubleshooting queries, technical-document queries, greetings and out-of-scope queries into their respective handling paths.

---

## Retriever

The retriever interacts with the ChromaDB knowledge collections to retrieve relevant information.

The collections are organized according to their respective knowledge sources:

| Collection | Knowledge Source |
|---|---|
| `faq` | FAQ Dataset |
| `tickets` | Support Tickets |
| `telecom_pdf` | Technical PDF |

---

## RAG Pipeline

The RAG pipeline uses retrieved information to provide context for response generation.

The pipeline connects retrieval with answer generation to produce responses grounded in the selected knowledge source.

---

## Indexing Pipeline

Each source is processed through its own indexing script.

| Script | Responsibility |
|---|---|
| `indexing_faq.py` | Index FAQ data |
| `indexing_tickets.py` | Index support tickets |
| `indexing_pdf.py` | Index technical PDF |

The indexing scripts populate the respective knowledge collections used during query processing.

---

## Application Interface

The application is built using Streamlit and provides a chat-based interface for interacting with the RAG system.

The interface allows users to submit queries and view the generated responses.

---

# Installation and Setup

## 1. Clone the Repository

```bash
git clone https://github.com/shruti18sk/Telecom-RAG-Assistant.git

cd Telecom-RAG-Assistant
```

## 2. Install Dependencies

Install the project dependencies using uv:

```bash
uv sync
```

## 3. Configure Environment Variables

Create a `.env` file using the provided `.env.example`.

Configure the required environment variables before running the application.

## 4. Index the Knowledge Sources

Run the indexing scripts to prepare the knowledge collections.

```bash
uv run python indexing_faq.py
```

```bash
uv run python indexing_tickets.py
```

```bash
uv run python indexing_pdf.py
```

## 5. Start the Application

Launch the Streamlit application:

```bash
uv run streamlit run app.py
```

The application will be available at the local Streamlit URL displayed in the terminal.

---

# Evaluation

The project includes benchmark generation and evaluation scripts for assessing the RAG pipeline.

## Evaluation Metrics

| Metric | Purpose |
|---|---|
| Router Accuracy | Measures the accuracy of query routing |
| Retrieval Hit@k | Measures whether relevant information is retrieved within the top-k results |
| Answer Quality | Evaluates the relevance and correctness of generated responses |
| Faithfulness | Evaluates whether generated responses are grounded in retrieved context |

---

## Benchmark Generation

The benchmark generation script is used to prepare evaluation data.

```bash
uv run python build_benchmark.py
```

---

## Running Evaluation

Execute the evaluation script:

```bash
uv run python evaluate.py
```

The evaluation workflow is intended to assess the routing, retrieval and answer-generation components of the pipeline.

---

# Example Queries

The following queries demonstrate the different handling paths and knowledge sources of the application.

| Query | Expected Source / Handling |
|---|---|
| How can I check my data balance? | FAQ |
| Does my plan include EU roaming? | FAQ |
| I was charged twice for my monthly bill. | Support Tickets |
| My internet stopped working after switching to 4G. | Support Tickets |
| What is the difference between eSIM and iSIM? | Technical Guide |
| What are the speed characteristics of 4G LTE? | Technical Guide |
| Hi | Greeting |
| What is the capital of France? | Out-of-Scope |

---

# Future Improvements

- Hybrid retrieval combining dense and sparse search.
- Reranking retrieved documents to improve relevance.
- Conversational memory for multi-turn interactions.
- Source citations in generated answers.
- Automated evaluation integration into CI workflows.
- Deployment for wider accessibility.

---

# Author

**Shruti Singh Kushwah**

[GitHub](https://github.com/shruti18sk)

---

<p align="center">
  <sub>Telecom RAG Assistant · Retrieval · Routing · Grounded Generation</sub>
</p>



