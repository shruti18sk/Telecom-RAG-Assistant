
---

<div align="center">

# How It Works

</div>

<table>
<tr>
<td align="center" width="20%">
<h3>01</h3>
<strong>Route</strong>
</td>
<td align="center" width="20%">
<h3>02</h3>
<strong>Retrieve</strong>
</td>
<td align="center" width="20%">
<h3>03</h3>
<strong>Context</strong>
</td>
<td align="center" width="20%">
<h3>04</h3>
<strong>Generate</strong>
</td>
</tr>
</table>

### <img src="https://img.shields.io/badge/STEP_01-ROUTING-blue?style=flat-square" />

Incoming queries are classified and directed to the appropriate knowledge source.

| Route | Destination |
|---|---|
| FAQ | FAQ Collection |
| Support Tickets | Tickets Collection |
| Technical Questions | PDF Collection |
| Greetings | Direct Response |
| Out-of-Scope | Guard Response |

### <img src="https://img.shields.io/badge/STEP_02-RETRIEVAL-green?style=flat-square" />

The retriever searches the selected ChromaDB collection to identify relevant information related to the query.

### <img src="https://img.shields.io/badge/STEP_03-CONTEXT-orange?style=flat-square" />

Retrieved information is passed to the RAG pipeline as context for generating a relevant response.

### <img src="https://img.shields.io/badge/STEP_04-GENERATION-purple?style=flat-square" />

The pipeline generates an answer using the retrieved information rather than relying solely on a general response.

---

# Knowledge Sources

<table>
<tr>
<td align="center" width="33%">

<img src="https://img.shields.io/badge/01-FAQ-2563EB?style=for-the-badge" />

### FAQ Dataset

Structured questions and answers for common telecom queries.

<code>faq.csv</code>

<code>faq</code>

</td>

<td align="center" width="33%">

<img src="https://img.shields.io/badge/02-TICKETS-059669?style=for-the-badge" />

### Support Tickets

Historical support cases used for retrieving troubleshooting information.

<code>tickets.db</code>

<code>tickets</code>

</td>

<td align="center" width="33%">

<img src="https://img.shields.io/badge/03-PDF-9333EA?style=for-the-badge" />

### Technical Guide

Telecom technical documentation used for technical queries.

<code>telecom_guide.pdf</code>

<code>telecom_pdf</code>

</td>
</tr>
</table>

---

# Tech Stack

<table>
<tr>
<td align="center" width="25%">

<img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" />

</td>
<td>

Application logic, routing, retrieval and pipeline implementation.

</td>
</tr>

<tr>
<td align="center">

<img src="https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white" />

</td>
<td>

Interactive chat interface.

</td>
</tr>

<tr>
<td align="center">

<img src="https://img.shields.io/badge/ChromaDB-5E5E5E?style=for-the-badge" />

</td>
<td>

Vector storage and retrieval of indexed knowledge.

</td>
</tr>

<tr>
<td align="center">

<img src="https://img.shields.io/badge/uv-DE5FE9?style=for-the-badge" />

</td>
<td>

Project dependency and environment management.

</td>
</tr>
</table>

---

# Pipeline Components

<table>
<tr>
<td width="35%">

<img src="https://img.shields.io/badge/COMPONENT-01-blue?style=flat-square" />

### Query Router

</td>
<td>

Classifies queries and selects the appropriate processing path based on the query category.

</td>
</tr>

<tr>
<td>

<img src="https://img.shields.io/badge/COMPONENT-02-green?style=flat-square" />

### Retriever

</td>
<td>

Retrieves relevant information from the selected ChromaDB collection.

</td>
</tr>

<tr>
<td>

<img src="https://img.shields.io/badge/COMPONENT-03-orange?style=flat-square" />

### RAG Pipeline

</td>
<td>

Combines retrieved information with the user query to generate a context-grounded response.

</td>
</tr>

<tr>
<td>

<img src="https://img.shields.io/badge/COMPONENT-04-purple?style=flat-square" />

### Indexing

</td>
<td>

Separate scripts process FAQ data, support tickets and technical PDF documents.

</td>
</tr>

<tr>
<td>

<img src="https://img.shields.io/badge/COMPONENT-05-red?style=flat-square" />

### Streamlit Interface

</td>
<td>

Provides the interface for submitting queries and displaying responses.

</td>
</tr>
</table>

---

# Installation

<img src="https://img.shields.io/badge/STEP_01-CLONE-blue?style=flat-square" />

### Clone Repository

```bash
git clone https://github.com/shruti18sk/Telecom-RAG-Assistant.git

cd Telecom-RAG-Assistant
```

<img src="https://img.shields.io/badge/STEP_02-INSTALL-green?style=flat-square" />

### Install Dependencies

```bash
uv sync
```

<img src="https://img.shields.io/badge/STEP_03-CONFIGURE-orange?style=flat-square" />

### Configure Environment

Create a `.env` file using `.env.example` and configure the required environment variables.

<img src="https://img.shields.io/badge/STEP_04-INDEX-purple?style=flat-square" />

### Index Knowledge Sources

```bash
uv run python indexing_faq.py
```

```bash
uv run python indexing_tickets.py
```

```bash
uv run python indexing_pdf.py
```

<img src="https://img.shields.io/badge/STEP_05-RUN-red?style=flat-square" />

### Run Application

```bash
uv run streamlit run app.py
```

---

# Evaluation

<p align="center">

<img src="https://img.shields.io/badge/EVALUATION-ROUTING-blue?style=for-the-badge" />
<img src="https://img.shields.io/badge/EVALUATION-RETRIEVAL-green?style=for-the-badge" />
<img src="https://img.shields.io/badge/EVALUATION-GENERATION-purple?style=for-the-badge" />

</p>

| Metric | Description |
|---|---|
| Router Accuracy | Correct classification and routing of queries |
| Retrieval Hit@k | Presence of relevant retrieved information within the top-k results |
| Answer Quality | Relevance and correctness of generated responses |
| Faithfulness | Grounding of answers in retrieved context |

### Benchmark Generation

```bash
uv run python build_benchmark.py
```

### Evaluation Execution

```bash
uv run python evaluate.py
```

---

# Example Queries

<table>
<tr>
<th>Category</th>
<th>Example</th>
</tr>

<tr>
<td>

<img src="https://img.shields.io/badge/FAQ-blue?style=flat-square" />

</td>
<td>

How can I check my data balance?

</td>
</tr>

<tr>
<td>

<img src="https://img.shields.io/badge/FAQ-blue?style=flat-square" />

</td>
<td>

Does my plan include EU roaming?

</td>
</tr>

<tr>
<td>

<img src="https://img.shields.io/badge/TICKETS-green?style=flat-square" />

</td>
<td>

I was charged twice for my monthly bill.

</td>
</tr>

<tr>
<td>

<img src="https://img.shields.io/badge/TICKETS-green?style=flat-square" />

</td>
<td>

My internet stopped working after switching to 4G.

</td>
</tr>

<tr>
<td>

<img src="https://img.shields.io/badge/TECHNICAL-purple?style=flat-square" />

</td>
<td>

What is the difference between eSIM and iSIM?

</td>
</tr>

<tr>
<td>

<img src="https://img.shields.io/badge/TECHNICAL-purple?style=flat-square" />

</td>
<td>

What are the speed characteristics of 4G LTE?

</td>
</tr>

<tr>
<td>

<img src="https://img.shields.io/badge/GREETING-gray?style=flat-square" />

</td>
<td>

Hi

</td>
</tr>

<tr>
<td>

<img src="https://img.shields.io/badge/OUT_OF_SCOPE-red?style=flat-square" />

</td>
<td>

What is the capital of France?

</td>
</tr>
</table>

---

# Future Improvements

<table>
<tr>
<td align="center">

<img src="https://img.shields.io/badge/01-Hybrid%20Retrieval-blue?style=flat-square" />

</td>
<td>

Combine dense and sparse retrieval methods.

</td>
</tr>

<tr>
<td align="center">

<img src="https://img.shields.io/badge/02-Reranking-purple?style=flat-square" />

</td>
<td>

Improve retrieved document relevance through reranking.

</td>
</tr>

<tr>
<td align="center">

<img src="https://img.shields.io/badge/03-Memory-green?style=flat-square" />

</td>
<td>

Add conversational memory for multi-turn interactions.

</td>
</tr>

<tr>
<td align="center">

<img src="https://img.shields.io/badge/04-Citations-orange?style=flat-square" />

</td>
<td>

Display sources supporting generated responses.

</td>
</tr>

<tr>
<td align="center">

<img src="https://img.shields.io/badge/05-CI-red?style=flat-square" />

</td>
<td>

Integrate automated evaluation into CI workflows.

</td>
</tr>

<tr>
<td align="center">

<img src="https://img.shields.io/badge/06-Deployment-gray?style=flat-square" />

</td>
<td>

Deploy the application for wider accessibility.

</td>
</tr>
</table>

---

# Author

<p align="center">

<strong>Shruti Singh Kushwah</strong>

<a href="https://github.com/shruti18sk">
<img src="https://img.shields.io/badge/GitHub-shruti18sk-181717?style=for-the-badge&logo=github" />
</a>

</p>


