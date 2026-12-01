# Telecom RAG Assistant

<p align="center">
  <img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/RAG-8B5CF6?style=for-the-badge" />
  <img src="https://img.shields.io/badge/LangChain-1C3C3C?style=for-the-badge&logo=langchain&logoColor=white" />
  <img src="https://img.shields.io/badge/Groq-F55036?style=for-the-badge" />
  <img src="https://img.shields.io/badge/ChromaDB-5E5E5E?style=for-the-badge" />
  <img src="https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white" />
  <img src="https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white" />
</p>

<p align="center">
  <strong>A multi-source Retrieval-Augmented Generation system for telecom customer support.</strong>
</p>

<p align="center">
  <a href="#performance-evaluation">Performance</a> •
  <a href="#system-architecture">Architecture</a> •
  <a href="#knowledge-sources">Knowledge Sources</a> •
  <a href="#installation-and-setup">Installation</a>
</p>

---

## Overview

Telecom RAG Assistant is a domain-specific question-answering application designed to answer telecom customer queries using company knowledge rather than relying solely on general-purpose LLM responses.

The system combines **Retrieval-Augmented Generation (RAG)** with **LLM-based query routing** to identify relevant knowledge sources, retrieve contextual information and generate grounded responses.

The application uses three independently indexed knowledge sources:

- **FAQ Dataset:** Structured frequently asked questions.
- **Support Tickets:** Historical support cases stored in SQLite.
- **Technical Guide:** Telecom documentation in PDF format.

An LLM router selects the relevant source or sources for each query. Greetings and out-of-scope queries are handled through separate processing paths.

---

# Screenshots

## Chat Interface

![Application Home](screenshots/app-home.png)

## Greeting Handling

![Greeting Handling](screenshots/greetings.png)

## Data and Roaming

![Data and Roaming](screenshots/data-and-roaming.png)

## Out-of-Scope Handling

![Out of Scope](screenshots/out-of-scope.png)

---

# Performance Evaluation

<details open>
<summary><strong>Benchmark Results — Source Routing vs All-Source Retrieval</strong></summary>

<br>

The LLM router was evaluated on a **100-question labelled benchmark** to measure its impact on retrieval efficiency and context sufficiency.

<table>
<tr>
<td align="center" width="50%">

<h3>52%</h3>

<strong>Fewer Retrieved Documents</strong>

<sub>Reduction in retrieved documents per question</sub>

</td>
<td align="center" width="50%">

<h3>93%</h3>

<strong>Context Sufficiency</strong>

<sub>Questions with sufficient retrieved context</sub>

</td>
</tr>
</table>

### Retrieval Efficiency

| Retrieval Strategy | Avg. Documents / Question |
|---|---:|
| All-source retrieval | 9 |
| Routed retrieval | 4.3 |
| <strong>Reduction</strong> | <strong>52%</strong> |

### Context Sufficiency

| Retrieval Strategy | Context Sufficiency |
|---|---:|
| All three sources | 99% |
| Router-selected sources | 93% |

### Visual Comparison

**Average retrieved documents per question**

<sub>All-source retrieval</sub>

<code>9.0 documents</code>

<sub>Router-selected retrieval</sub>

<code>4.3 documents</code>

<p>
<strong>All-source retrieval</strong><br/>
<progress value="9" max="9"></progress> 9.0
</p>

<p>
<strong>Routed retrieval</strong><br/>
<progress value="4.3" max="9"></progress> 4.3
</p>

### Context Sufficiency Comparison

<p>
<strong>All-source retrieval — 99%</strong><br/>
<progress value="99" max="100"></progress>
</p>

<p>
<strong>Router-selected retrieval — 93%</strong><br/>
<progress value="93" max="100"></progress>
</p>

<blockquote>
The router reduced the average number of retrieved documents from 9 to 4.3 per question, achieving a 52% reduction while maintaining sufficient context for 93% of benchmark questions, compared with 99% when searching all three sources.
</blockquote>

</details>

<details>
<summary><strong>Benchmark Interpretation</strong></summary>

- The router reduces the retrieval search space by selecting relevant knowledge sources.
- Routed retrieval retrieves an average of 4.3 documents per question instead of 9.
- Context sufficiency remains at 93% with routed retrieval.
- All-source retrieval achieves 99% context sufficiency in the same benchmark.

The benchmark highlights the trade-off between retrieval efficiency and context coverage.

</details>

---

# System Architecture

```mermaid
flowchart TD

    A["User Query"] --> B["LLM Query Router"]

    B --> C{"Query Category"}

    C -->|FAQ| D["FAQ Collection"]
    C -->|Support Ticket| E["Tickets Collection"]
    C -->|Technical Question| F["PDF Collection"]

    C -->|Greeting| G["Direct Response"]
    C -->|Out of Scope| H["Guard Response"]

    D --> I["Retriever"]
    E --> I
    F --> I

    I --> J["RAG Pipeline"]
    J --> K["Groq LLM"]
    K --> L["Generated Answer"]

    classDef input fill:#DBEAFE,stroke:#2563EB,color:#1E3A8A
    classDef router fill:#F3E8FF,stroke:#9333EA,color:#581C87
    classDef decision fill:#FEF3C7,stroke:#D97706,color:#92400E
    classDef database fill:#D1FAE5,stroke:#059669,color:#064E3B
    classDef retrieval fill:#CFFAFE,stroke:#0891B2,color:#164E63
    classDef pipeline fill:#FFE4E6,stroke:#E11D48,color:#881337
    classDef output fill:#DCFCE7,stroke:#16A34A,color:#14532D
    classDef special fill:#E5E7EB,stroke:#6B7280,color:#1F2937

    class A input
    class B router
    class C decision
    class D,E,F database
    class I retrieval
    class J,K pipeline
    class L output
    class G,H special
```

---

# How It Works

<details open>
<summary><strong>1. Query Input</strong></summary>

Users submit telecom-related questions through the Streamlit chat interface.

The query is passed to the application's processing pipeline.

</details>

<details>
<summary><strong>2. LLM-Based Query Routing</strong></summary>

The router determines which knowledge source is most relevant to the incoming query.

| Query Category | Processing Path |
|---|---|
| FAQ | FAQ knowledge base |
| Support Ticket | Ticket knowledge base |
| Technical Question | PDF knowledge base |
| Greeting | Direct response |
| Out-of-Scope | Guard response |

The routing process selects the relevant collection rather than searching all sources for every query.

</details>

<details>
<summary><strong>3. Information Retrieval</strong></summary>

The retriever searches the selected ChromaDB collection for relevant documents.

The system uses source-specific retrieval to reduce the number of documents retrieved during query processing.

</details>

<details>
<summary><strong>4. Context Processing</strong></summary>

Retrieved information is passed into the RAG pipeline as contextual input for response generation.

</details>

<details>
<summary><strong>5. Response Generation</strong></summary>

The language model generates a response using the retrieved contextual information.

</details>

<details>
<summary><strong>6. Special Query Handling</strong></summary>

Greetings and out-of-scope queries follow separate handling paths without executing standard knowledge retrieval.

</details>

---

# Knowledge Sources

The system maintains three independent ChromaDB collections corresponding to the underlying knowledge sources.

<details open>
<summary><strong>FAQ Dataset</strong></summary>

| Property | Value |
|---|---|
| Source | FAQ Dataset |
| Format | CSV |
| Collection | `faq` |

Provides structured information for commonly asked telecom questions such as data balance, roaming and service-related queries.

</details>

<details>
<summary><strong>Support Tickets</strong></summary>

| Property | Value |
|---|---|
| Source | Historical Support Tickets |
| Format | SQLite Database |
| Collection | `tickets` |

Contains historical customer support cases that can be retrieved for troubleshooting-related queries.

</details>

<details>
<summary><strong>Technical Guide</strong></summary>

| Property | Value |
|---|---|
| Source | Telecom Guide |
| Format | PDF |
| Collection | `telecom_pdf` |

Contains telecom documentation indexed for retrieval during technical question processing.

</details>

---

# Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core application logic and pipeline implementation |
| LangChain | RAG workflow and LLM integration |
| Groq | Language model inference |
| ChromaDB | Vector storage and retrieval |
| SQLite | Storage for historical support tickets |
| Streamlit | Interactive chatbot interface |
| HuggingFace MiniLM | Embeddings for knowledge indexing |
| uv | Dependency and environment management |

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

<details open>
<summary><strong>Query Router</strong></summary>

The router classifies incoming queries and selects the appropriate knowledge source for retrieval.

It handles FAQ, support-ticket, technical-document, greeting and out-of-scope queries through separate processing paths.

</details>

<details>
<summary><strong>Retriever</strong></summary>

The retrieval component searches the ChromaDB collection selected by the router.

| Collection | Knowledge Source |
|---|---|
| `faq` | FAQ Dataset |
| `tickets` | Support Tickets |
| `telecom_pdf` | Technical PDF |

</details>

<details>
<summary><strong>RAG Pipeline</strong></summary>

The RAG pipeline combines retrieved information with the user query to provide contextual input for language model response generation.

</details>

<details>
<summary><strong>Indexing Pipeline</strong></summary>

Separate scripts are used to process and index each knowledge source.

| Script | Responsibility |
|---|---|
| `indexing_faq.py` | Index FAQ data |
| `indexing_tickets.py` | Index support tickets |
| `indexing_pdf.py` | Index technical PDF |

</details>

<details>
<summary><strong>Application Interface</strong></summary>

The Streamlit interface provides the chat-based application for submitting questions and viewing generated responses.

</details>

---

# Installation and Setup

<details open>
<summary><strong>Step 1 — Clone the Repository</strong></summary>

```bash
git clone https://github.com/shruti18sk/Telecom-RAG-Assistant.git

cd Telecom-RAG-Assistant
```

</details>

<details>
<summary><strong>Step 2 — Install Dependencies</strong></summary>

```bash
uv sync
```

</details>

<details>
<summary><strong>Step 3 — Configure Environment Variables</strong></summary>

Create a `.env` file using the provided `.env.example`.

Configure the required environment variables before running the application.

</details>

<details>
<summary><strong>Step 4 — Index the Knowledge Sources</strong></summary>

Index the FAQ dataset:

```bash
uv run python indexing_faq.py
```

Index the support tickets:

```bash
uv run python indexing_tickets.py
```

Index the technical PDF:

```bash
uv run python indexing_pdf.py
```

</details>

<details>
<summary><strong>Step 5 — Run the Application</strong></summary>

```bash
uv run streamlit run app.py
```

The application will be available at the local Streamlit URL displayed in the terminal.

</details>

---

# Evaluation

The project includes benchmark generation and evaluation scripts for assessing the RAG pipeline.

## Evaluation Metrics

| Metric | Purpose |
|---|---|
| Router Accuracy | Measures query routing accuracy |
| Retrieval Hit@k | Measures whether relevant information appears within the retrieved top-k documents |
| Answer Quality | Evaluates generated response relevance and correctness |
| Faithfulness | Evaluates grounding in retrieved context |

## Benchmark Generation

Generate the benchmark dataset:

```bash
uv run python build_benchmark.py
```

## Running Evaluation

Execute the evaluation script:

```bash
uv run python evaluate.py
```

<details>
<summary><strong>Benchmark Summary</strong></summary>

The labelled benchmark evaluates retrieval performance and contextual sufficiency when the router selects knowledge sources compared with searching all three sources.

| Result | Value |
|---|---:|
| Benchmark Questions | 100 |
| All-source Retrieval | 9 documents/question |
| Routed Retrieval | 4.3 documents/question |
| Document Reduction | 52% |
| Routed Context Sufficiency | 93% |
| All-source Context Sufficiency | 99% |

</details>

---

# Example Queries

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

