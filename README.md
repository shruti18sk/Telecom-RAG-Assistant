# 📡 Telecom RAG Assistant

![Python](https://img.shields.io/badge/Python-3.14%2B-blue)
![LangChain](https://img.shields.io/badge/LangChain-RAG-green)
![Groq](https://img.shields.io/badge/LLM-Groq-orange)
![ChromaDB](https://img.shields.io/badge/Vector%20DB-ChromaDB-purple)
![Streamlit](https://img.shields.io/badge/UI-Streamlit-red)

A telecom customer-care chatbot built with **Retrieval-Augmented Generation (RAG)**. It answers customer questions **only from the company's own data**, and an **LLM router** decides which knowledge source (FAQ, support tickets or telecom guide) to search for each question.

## Table of Contents

- [Screenshots](#screenshots)
- [Key Features](#key-features)
- [How It Works](#how-it-works)
- [The LLM Router](#the-llm-router)
- [Router Evaluation](#router-evaluation)
- [Knowledge Sources](#knowledge-sources)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Setup](#setup)
- [Run](#run)
- [Tested Examples](#tested-examples)
- [Design Decisions](#design-decisions)
- [Limitations](#limitations)
- [Troubleshooting](#troubleshooting)
- [Future Improvements](#future-improvements)
- [Author](#author)

## Screenshots

### 1. Home page
The Streamlit app opens with a clean, dark chat interface for telecom questions.

![App home](screenshots/app-home.png)

### 2. Greeting
Simple greetings get a friendly reply from the telecom care assistant.

![Greeting](screenshots/greetings.png)

### 3. Troubleshooting and roaming answers
A data problem is routed to past support tickets and answered with step-by-step fixes. A charges question is routed to the FAQ and answered with real prices.

![Data troubleshooting and roaming answers](screenshots/data-and-roaming.png)

### 4. Out-of-scope question
Questions outside telecom are politely refused, so the bot stays inside its job.

![Out-of-scope question](screenshots/out-of-scope.png)

## Key Features

- **LLM router:** reads each question and returns JSON such as `{"sources": ["tickets"]}`, so only the relevant source is searched.
- **Three knowledge sources:** FAQ entries (CSV), resolved support tickets (SQLite) and a telecom guide (PDF), each stored in its own ChromaDB collection.
- **Grounded answers:** the LLM is told to answer **only** from the retrieved context. If the context is not enough, it says so and suggests calling 611 or using the MyTelecom app.
- **Safe fallback:** if the router returns invalid JSON or an unknown source name, the app searches all three sources instead of crashing.
- **Measured routing quality:** `eval_router.py` runs hand-labelled questions through the router and reports accuracy, fallbacks, documents retrieved and routing time.
- **Two interfaces:** a Streamlit web app (`app.py`) and a command-line chatbot (`main.py`) that streams the answer.
- **Local embeddings:** HuggingFace `all-MiniLM-L6-v2` runs on your machine, so only the LLM calls use an API.

## How It Works

```mermaid
flowchart TD
    A[Customer question] --> B[LLM Router<br/>router.py]
    B -->|valid JSON| C{Which sources?}
    B -->|invalid or empty output| F[Fallback: search all 3 sources]
    C -->|faq| D1[(FAQ collection)]
    C -->|tickets| D2[(Tickets collection)]
    C -->|telecom_pdf| D3[(Telecom PDF collection)]
    F --> D1
    F --> D2
    F --> D3
    D1 --> E[Top 3 matches per chosen source]
    D2 --> E
    D3 --> E
    E --> G[Format context<br/>rag_pipeline.py]
    G --> H[Prompt + Groq LLM]
    H --> I[Answer to customer]
```

Step by step:

1. The customer asks a question in the web app or the command line.
2. The **router** (`router.py`) sends the question to the LLM with a short description of each source and gets back JSON with one or more source names.
3. `retriever.py` searches **only** the chosen ChromaDB collections (top 3 matches from each).
4. Each retrieved document is tagged with its source (`[FAQ]`, `[TICKETS]`, `[TELECOM_PDF]`) and put into the prompt as context.
5. The LLM answers using only that context. If the context is empty or not enough, the system prompt tells it to say so and point the customer to 611 or the MyTelecom app.

## The LLM Router

The router is a small LangChain chain: `prompt | ChatGroq | JsonOutputParser`.

```python
{"sources": ["faq"]}                 # plans, charges, roaming, how to enable a feature
{"sources": ["tickets"]}             # past problems with step-by-step fixes
{"sources": ["telecom_pdf"]}         # background explanations: SIM types, PIN/PUK, SIM swap fraud
{"sources": ["tickets", "faq"]}      # a question can use more than one source
```

How it behaves:

- The LLM runs with `temperature=0`, so routing is as consistent as possible.
- The prompt tells the model to output **only** a JSON object, with no explanation. Without that instruction the model sometimes answers in plain text and the JSON parser fails.
- The output is parsed into a Python dictionary with `JsonOutputParser`.
- Source names that are not in the known list are ignored.
- If nothing valid is left (or the router call fails), **all three sources are searched**. The app may then be less precise, but it still answers.

## Router Evaluation

`eval_router.py` runs hand-labelled questions through the router and reports routing quality. It uses the same fallback rule as `retriever.py`, and it counts how often the fallback was needed, so a broken router cannot hide behind a high score.

| Metric | Result |
|---|---|
| Correct source (first prompt) | 12 / 13 |
| Correct source (after prompt fix) | 13 / 13 |
| Fallbacks used | 0 |
| Avg documents retrieved per question | 3.2 (9 without the router) |
| Avg router time per question | 0.16 s |

What happened during testing:

- With the first prompt, one question ("How do I enable VoLTE on my phone?") was routed to the PDF, but the answer lives in the FAQ. The prompt was refined so that "how do I enable or change a feature" questions include the FAQ.
- While editing the prompt, the "return only JSON" instruction was accidentally removed. The evaluation showed **11 fallbacks out of 13**, and the debug output showed the model answering in plain text. Restoring the instruction brought fallbacks back to 0.

Run it yourself:

```
uv run eval_router.py
```

**Note:** the prompt was refined after the first run, so these 13 questions are not a fully independent test. This is a small sanity check, not a benchmark.

## Knowledge Sources

| Source | Content | Built from | Chroma collection |
|---|---|---|---|
| FAQ | Policies, plans, charges, how-to answers (25 entries) | `database/faq.csv` | `faq` |
| Support tickets | Resolved cases with issue, description and resolution (19 tickets) | `database/tickets.db` (SQLite, only `resolved` status) | `tickets` |
| Telecom guide | Services, SIM and device information (9 pages, 37 chunks) | `database/telecom_guide.pdf` | `telecom_pdf` |

Indexing details:

- **FAQ:** each row becomes one document in the form `Q: ... A: ...`, with category and FAQ id as metadata.
- **Tickets:** each resolved ticket becomes one document with the issue type, description and resolution, with ticket id and category as metadata.
- **PDF:** split with `RecursiveCharacterTextSplitter` (chunk size 600, overlap 100) so each chunk is small enough to retrieve precisely.
- All three use the same embedding model: `sentence-transformers/all-MiniLM-L6-v2`.

## Tech Stack

| Part | Tool |
|---|---|
| Language | Python |
| RAG framework | LangChain |
| LLM | Groq (Qwen model, set in `router.py` and `rag_pipeline.py`) |
| Vector database | ChromaDB (persisted in `chroma_store/`) |
| Embeddings | HuggingFace `all-MiniLM-L6-v2` |
| Data loading | pandas, sqlite3, pypdf |
| Web UI | Streamlit (custom dark theme with CSS) |
| Package manager | uv |

## Project Structure

```
Telecom-RAG-Assistant/
├── app.py                # Streamlit web app (chat UI)
├── main.py               # Command-line chatbot with streaming output
├── router.py             # LLM router: picks which source(s) to search
├── retriever.py          # Searches the chosen ChromaDB collection(s)
├── rag_pipeline.py       # Prompt + Groq LLM chain
├── eval_router.py        # Evaluates routing quality on labelled questions
├── indexing_faq.py       # Builds the FAQ index from faq.csv
├── indexing_tickets.py   # Builds the tickets index from tickets.db
├── indexing_pdf.py       # Builds the guide index from telecom_guide.pdf
├── database/             # faq.csv, tickets.db, telecom_guide.pdf
├── screenshots/          # Images used in this README
├── .env.example          # Template for your API key
├── pyproject.toml        # Dependencies
└── uv.lock               # Exact package versions
```

## Setup

**Requirements:** Python 3.14 or newer, [uv](https://docs.astral.sh/uv/) and a free [Groq API key](https://console.groq.com/).

1. **Clone the repo**
   ```
   git clone https://github.com/shruti18sk/Telecom-RAG-Assistant.git
   cd Telecom-RAG-Assistant
   ```

2. **Install packages**
   ```
   uv sync
   ```

3. **Add your API key.** Copy `.env.example` to `.env` and put your real key inside:
   ```
   GROQ_API_KEY=your_groq_api_key_here
   ```
   Never commit `.env`. It is already listed in `.gitignore`.

4. **Build the vector indexes.** Run each command **once**:
   ```
   uv run indexing_faq.py
   uv run indexing_tickets.py
   uv run indexing_pdf.py
   ```
   Running a script twice stores duplicate vectors. Each script prints how many vectors it stored (25 for FAQ, 19 for tickets, 37 for the PDF).

## Run

**Web app**
```
uv run streamlit run app.py
```

**Command line**
```
uv run main.py
```
Type a question and press Enter. Type `quit` to exit.

**Test the router alone**
```
uv run router.py
```
This prints the source chosen for three sample questions.

**Evaluate the router**
```
uv run eval_router.py
```

## Tested Examples

| Question | Router picks | Result |
|---|---|---|
| What are the roaming charges? | `faq` | Gives the EU bundle price and the per-MB and per-minute rates without a bundle |
| My mobile data is not working, what should I do? | `tickets` | Gives the Airplane mode and APN reset steps from resolved tickets |
| How do I activate my new SIM card? | `telecom_pdf` | Routed correctly, but the guide has no activation steps, so the bot says it has no information |
| My data stopped working after I changed my plan. | `tickets` + `faq` | Uses two sources and finds the rule that plan changes start at the next billing cycle |
| What is the capital of France? | any | Politely refused as out of scope |

## Design Decisions

- **Why a router instead of searching everything?** Searching all three sources for every question returns 9 documents, and many are irrelevant. Routing sends only the relevant source's documents to the LLM, which keeps the context smaller and cleaner. In the evaluation the average dropped from 9 to 3.2 documents per question. The router adds one extra LLM call (about 0.16 s on average).
- **Why separate collections?** The FAQ, tickets and guide have different shapes (short Q&A, case records, long text). Keeping them apart lets the router choose between them.
- **Why a fallback to all sources?** An LLM can return bad JSON or a wrong name. Falling back to all sources means a router mistake costs some precision, but never an error screen.
- **Why count fallbacks in the evaluation?** A fallback always includes the right source, so without counting them a broken router can still look accurate.
- **Why "answer only from context"?** For customer care, a wrong confident answer is worse than saying "I don't know". The prompt tells the model to admit when the context is not enough.
- **Why local embeddings?** They are free, fast for a small dataset and need no extra API key.

## Limitations

- The router only chooses the source. Inside each source, retrieval is a plain similarity search (top 3).
- The router was evaluated on a small hand-labelled set of 13 questions, and the prompt was tuned after the first run, so the 13/13 score is optimistic.
- The web app answers each question on its own and does not use earlier messages as context.
- The knowledge base is small and made for demonstration. The guide, for example, has no SIM activation steps, and the bot correctly says it has no information instead of inventing steps.

## Troubleshooting

| Problem | Fix |
|---|---|
| `ModuleNotFoundError: No module named 'langchain_chroma'` | You are using the wrong Python. Run with `uv run ...`, or activate `.venv` first. |
| Bot says "the provided context is empty" | The Chroma collections are empty. Run the three indexing scripts once. |
| Answers repeat or retrieval looks odd after indexing | An indexing script was run twice. Delete the `chroma_store/` folder and run all three scripts once again. |
| `Fallbacks used` is high in `eval_router.py` | The router is not returning valid JSON. Check that the prompt still says to output only a JSON object. |
| Groq authentication error | Check that `.env` exists and contains a valid `GROQ_API_KEY`. |

## Future Improvements

- Add more unseen test questions to the router evaluation.
- Keep chat history so follow-up questions work ("and what about Europe?").
- Show which sources an answer used, as small citations in the UI.
- Add re-ranking or hybrid (keyword + vector) search inside each source.
- Expand the guide, for example with a SIM activation section.
- Deploy the app online.

## Author

**Shruti Singh Kushwah**
GitHub: [shruti18sk](https://github.com/shruti18sk)
