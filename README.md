📡 Shruti Telecom — RAG Customer Care Assistant

Your Queries. Our Network.

A Retrieval-Augmented Generation (RAG) chatbot that answers telecom customer-care questions using three knowledge sources: an FAQ, past support tickets, and a technical reference guide.

Show Image Show Image Show Image Show Image

Home screen

</div>
📑 Table of Contents
Overview
Features
Demo
How It Works
Knowledge Sources
Tech Stack
Project Structure
Getting Started
Evaluation
Example Questions
Limitations & Future Work
Author
🔎 Overview

Telecom customers ask very different kinds of questions: "How do I check my data balance?", "Why is my bill higher than usual?", "I have no signal after switching to 4G", or "How does VoLTE fallback work?". The answers live in different places, so a single vector search over everything gives mixed results.

This project solves that with a routed RAG pipeline:

An LLM router reads the question and decides which source to search (FAQ, support tickets, or the technical PDF).
A retriever fetches the most relevant chunks from that source in ChromaDB.
The RAG pipeline gives the retrieved context to the LLM, which writes a grounded, customer-friendly answer.

Greetings are answered directly, and questions that have nothing to do with telecom are politely declined.

✨ Features
Multi-source retrieval — FAQ, historical support tickets, and a technical reference guide, each indexed separately.
LLM JSON router — picks the right source (faq, tickets, or pdf) for every query.
Grounded answers — responses are built from retrieved documents, not from the model's memory.
Greeting handling — small talk gets a friendly reply without running a knowledge-base search.
Out-of-scope guardrail — general-knowledge questions (e.g. "What is the capital of France?") are politely declined.
Streamlit chat UI — custom dark theme with branding, sidebar, and chat history.
Evaluation suite — a 100-question golden dataset plus scripts to benchmark retrieval and answers.
Reproducible setup — dependencies pinned with uv.lock, secrets kept in .env.
🖼️ Demo
Home screen

Clean chat interface with the Shruti Telecom branding and an "Ask a Question" sidebar.

Home screen

Multi-source answers

The router sends the troubleshooting question to the support tickets (note the "Based on our support records" wording and the default APN fix) and the roaming-charges question to the FAQ.

Data and roaming

Greetings

Small talk is handled by the assistant directly.

Greetings

Out-of-scope questions

Anything unrelated to telecom is declined politely, and the user is guided back to supported topics.

Out of scope

⚙️ How It Works
greeting
out of scope
faq
tickets
pdf
User question in StreamlitUI
LLM Routerrouter.py
Friendly greeting reply
Polite decline
ChromaDB: FAQ
ChromaDB: Tickets
ChromaDB: Technical PDF
Retrieverretriever.py
RAG Pipelinerag_pipeline.py
LLM generates groundedanswer
Answer shown in chat
Step	File	What it does
1. Route	router.py	Uses the LLM to return a JSON decision on which source (FAQ / tickets / PDF) to query.
2. Retrieve	retriever.py	Queries the matching ChromaDB collection and returns the top relevant chunks.
3. Generate	rag_pipeline.py	Combines router, retriever, and LLM prompt to produce the final answer.
4. Serve	app.py	Streamlit chat interface that calls the pipeline.
📚 Knowledge Sources
Source	Collection	Content	Used for
FAQ	faq	25 customer-care Q&As (data, roaming, SIM, billing, voice, device, account)	Quick how-to answers, pricing, and policy questions
Support tickets	tickets	20 resolved/escalated tickets with description and resolution	Troubleshooting and real-world case-based answers
Technical guide (PDF)	telecom_pdf	9-page internal reference covering 2G–5G, troubleshooting, data plans, roaming, SIM, VoLTE, billing, and fraud prevention	Deeper technical explanations

Each source has its own indexing script, so it can be rebuilt independently.

🧰 Tech Stack
Language: Python
UI: Streamlit
Vector database: ChromaDB (persisted locally in chroma_store/)
LLM: configured through environment variables (see .env.example)
Package management: uv (pyproject.toml + uv.lock)
🗂️ Project Structure
Telecom-RAG-Assistant/
├── app.py                  # Streamlit chat UI
├── main.py                 # Project entry point
├── router.py               # LLM JSON router: picks FAQ / tickets / PDF
├── retriever.py            # Retrieves relevant chunks from ChromaDB
├── rag_pipeline.py         # Ties router + retriever + LLM together
├── indexing_faq.py         # Builds the FAQ collection
├── indexing_tickets.py     # Builds the support-tickets collection
├── indexing_pdf.py         # Builds the technical-PDF collection
├── build_benchmark.py      # Builds the evaluation benchmark
├── evaluate.py             # Runs the pipeline against the golden dataset
├── database/               # Source data (FAQ, tickets, technical guide)
├── evaluation/             # Benchmark datasets (50 and 100 test cases) + cache
├── screenshots/            # App screenshots used in this README
├── .env.example            # Template for required environment variables
├── pyproject.toml          # Project dependencies
└── uv.lock                 # Locked dependency versions

chroma_store/, .venv/, .env, and evaluation/pipeline_cache.json are git-ignored and are created locally.

🚀 Getting Started
1. Clone the repository
bash
git clone https://github.com/shruti18sk/Telecom-RAG-Assistant.git
cd Telecom-RAG-Assistant
2. Install dependencies

Using uv:

bash
uv sync
3. Configure environment variables
bash
cp .env.example .env        # Windows PowerShell: copy .env.example .env

Open .env and add your own API key(s). Never commit the .env file.

4. Build the vector indexes (one-time)
bash
python indexing_faq.py
python indexing_tickets.py
python indexing_pdf.py

This creates the local chroma_store/ folder with three collections.

5. Run the app
bash
streamlit run app.py

Then open the URL shown in the terminal (usually http://localhost:8501).

📊 Evaluation

Instead of judging the assistant by "it looks right in the demo", the project ships with a repeatable evaluation suite. Every change to the router, retriever, chunking, or prompts can be re-measured against the same golden dataset of 100 question-answer pairs.

Why evaluate each stage separately?

A RAG answer can go wrong in three different places, and the dataset is designed to catch each one:

Stage	Failure it catches	Example
Router	Question sent to the wrong source	A billing-dispute ticket question routed to the PDF
Retriever	Right source, wrong document retrieved	Asked about eSIM, but the SIM-swap chunk is returned
Generator	Right context, bad or unfaithful answer	Answer adds a price that is not in the retrieved text
Golden dataset
Collection (gold_collection)	Test cases	Source material	What the questions test
faq	30	All 25 FAQ entries (some covered from two angles)	How-to steps, pricing, policies, timings
tickets	30	All 20 support tickets (some covered from two angles)	Root causes, fixes, outcomes, compensation
telecom_pdf	40	All 8 content pages of the technical guide	Technical facts, thresholds, definitions, procedures
Total	100		

How the dataset was built:

Every FAQ entry, every ticket, and every content page of the PDF is covered at least once, so no source is left untested.
Questions are paraphrased instead of copied from the source, so retrieval has to match meaning, not exact words.
Each question has one clear gold document, so retrieval can be scored automatically.
All 100 questions are unique (no duplicates), and the reference answer is written only from the source text.
Test case format
json
{
  "id": "GEN-031",
  "gold_collection": "tickets",
  "gold_doc_id": "ticket-TK-009",
  "user_input": "Why does the QR code for my new iPhone's eSIM keep failing during activation?",
  "reference": "The QR code had a single-use expiry that was triggered during a failed attempt, so it stopped working for later scans."
}
Field	Meaning	Used to measure
id	Unique test case ID (GEN-001 ... GEN-100)	Tracking and error analysis
user_input	The customer question sent to the assistant	Input to the pipeline
gold_collection	Correct source: faq, tickets, or telecom_pdf	Router accuracy
gold_doc_id	Correct document: faq-N, ticket-TK-NNN, or pdf-page-N	Retrieval accuracy
reference	Ground-truth answer	Answer quality

Note: pdf-page-N is 0-indexed (PDF page 2 is pdf-page-1, PDF page 9 is pdf-page-8).

Metrics
Metric	Question it answers	How it is computed
Router accuracy	Did the router pick the right source?	predicted_collection == gold_collection, averaged over all cases
Retrieval hit rate (Hit@k)	Was the gold document in the top-k retrieved chunks?	gold_doc_id found in the top-k results, averaged over all cases
MRR (optional)	How high did the gold document rank?	Mean of 1 / rank of the gold document
Answer quality	Does the generated answer match the reference?	Generated answer compared with reference (semantic similarity or LLM-as-judge)
Faithfulness (optional)	Is the answer supported by the retrieved context?	Checks that the answer contains no facts missing from the context

Every metric is reported overall and per collection (faq, tickets, telecom_pdf), because an overall average can hide a weak source.

Evaluation files
File	Purpose
build_benchmark.py	Builds / refreshes the benchmark dataset
evaluate.py	Runs the pipeline on every test case and computes the metrics
evaluation/eval_generated_50.json	First benchmark (50 cases)
evaluation/golden_dataset_100.json	Golden benchmark (100 cases, balanced across all sources)
evaluation/pipeline_cache.json	Local cache of pipeline outputs for faster re-runs (git-ignored)
Running the evaluation
bash
# 1. Make sure the vector indexes exist
python indexing_faq.py
python indexing_tickets.py
python indexing_pdf.py

# 2. Build / refresh the benchmark
python build_benchmark.py

# 3. Run the evaluation
python evaluate.py
Results
Metric	Overall	faq	tickets	telecom_pdf
Router accuracy	fill	fill	fill	fill
Retrieval Hit@k	fill	fill	fill	fill
Answer quality	fill	fill	fill	fill

Replace _fill_ with the numbers printed by evaluate.py, and note the model and settings used (LLM, embedding model, top-k, chunk size) next to the table so results can be reproduced.

Error analysis

When a test case fails, check which stage broke first:

Router wrong → improve the router prompt or add few-shot examples.
Router right, document missing → tune chunk size, top-k, or the embedding model.
Document retrieved, answer wrong → tighten the generation prompt so the model sticks to the context.
Adding new test cases
Add an object in the same format to the dataset file in evaluation/.
Use a new unique id, the correct gold_collection, and the exact gold_doc_id.
Write reference using only text from the source document.
Re-run python evaluate.py and compare against the previous results.
💬 Example Questions
Try asking	Expected source
How do I check my data balance?	FAQ
What are the roaming charges in the EU?	FAQ
Why was I charged twice for my monthly plan?	Tickets
My internet stopped working after I switched to 4G	Tickets
What is the difference between eSIM and iSIM?	Technical PDF
What speeds does 4G LTE offer?	Technical PDF
Hi	Greeting
What is the capital of France?	Out of scope (declined)
🚧 Limitations & Future Work
Answer formatting (bullets and numbered lists) can occasionally collapse into a single paragraph; the prompt can be tightened.
The assistant answers one question at a time with limited conversation memory.
Possible next steps:
Hybrid retrieval (keyword + vector) and re-ranking
Conversation memory for follow-up questions
Source citations shown under each answer
Automated evaluation in CI
Deployment (Streamlit Community Cloud / Docker)
👩‍💻 Author

Shruti — @shruti18sk
