"""
50 generated questions par RAG evaluation  (RESUMABLE).
Generator + router + answer model + ragas judge = SAME model (router.MODEL).

Run:  uv run python evaluate.py
Agar Groq daily limit (TPD) aa jaye to script khud rukegi; baad mein dobara
wahi command chalao, wo wahin se aage badhegi (cache files evaluation/ mein hain).
"""
import json
import os
import random
import sqlite3
import time

import pandas as pd
from dotenv import load_dotenv
from pypdf import PdfReader
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser, StrOutputParser
from langchain_groq import ChatGroq
from langchain_huggingface import HuggingFaceEmbeddings

from ragas import evaluate, EvaluationDataset
from ragas.llms import LangchainLLMWrapper
from ragas.embeddings import LangchainEmbeddingsWrapper
from ragas.run_config import RunConfig
from ragas.metrics import (
    Faithfulness,
    ResponseRelevancy,
    LLMContextPrecisionWithReference,
    LLMContextRecall,
)

from router import MODEL, build_router, route
from retriever import build_retrievers, EMBED_MODEL
from rag_pipeline import SYSTEM_PROMPT, format_docs

load_dotenv()

FAQ_PATH = os.path.join("database", "faq.csv")
TICKETS_PATH = os.path.join("database", "tickets.db")
PDF_PATH = os.path.join("database", "telecom_guide.pdf")
EVAL_DIR = "evaluation"
QUESTIONS_PATH = os.path.join(EVAL_DIR, "eval_generated_50.json")
GEN_PARTIAL = os.path.join(EVAL_DIR, "gen_partial.json")
PIPE_CACHE = os.path.join(EVAL_DIR, "pipeline_cache.json")
SCORES_PARTIAL = os.path.join(EVAL_DIR, "scores_partial.csv")
RESULTS_CSV = os.path.join(EVAL_DIR, "eval_results_50.csv")

N_FAQ, N_TICKET, N_PDF = 17, 17, 16   # = 50
SEED = 42
CHUNK = 5                              # ragas ek baar mein itne questions score karta hai
INCLUDE_CONTEXT_PRECISION = False      # True karoge to ~9 extra LLM calls/question (bahut tokens)

GEN_PROMPT = """You write test questions for a telecom customer-care chatbot.
Read the source text and write ONE realistic question a customer or support agent
might ask, answerable ONLY from this text, plus the correct reference answer
(1-3 sentences, strictly based on the text).
Do not copy the question word for word from the text and do not mention "the text" or "the document".

Source text:
{text}

Return ONLY JSON: {{"question": "...", "answer": "..."}}"""


class DailyLimit(Exception):
    pass


def is_daily_limit(e) -> bool:
    s = str(e).lower()
    return "tokens per day" in s or "(tpd)" in s


def with_retry(fn, label):
    for attempt in range(4):
        try:
            return fn()
        except Exception as e:
            if is_daily_limit(e):
                raise DailyLimit(label)
            print(f"[{label}] retry {attempt+1}: {repr(e)[:120]}")
            time.sleep(10 * (attempt + 1))
    return None


def make_llm():
    
    return ChatGroq(model=MODEL, temperature=0, max_retries=2,
                    reasoning_effort="low")


def load_json(path, default):
    return json.load(open(path, encoding="utf-8")) if os.path.exists(path) else default


def save_json(path, obj):
    os.makedirs(EVAL_DIR, exist_ok=True)
    json.dump(obj, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)


# ---------------------------------------------------------------- generation
def load_source_items():
    faq = pd.read_csv(FAQ_PATH)
    faq_items = [(f"faq-{r['id']}", "faq", f"Q: {r['question']}\nA: {r['answer']}")
                 for _, r in faq.iterrows()]

    conn = sqlite3.connect(TICKETS_PATH)
    conn.row_factory = sqlite3.Row
    rows = conn.execute("SELECT * FROM tickets_file WHERE lower(STATUS)='resolved'").fetchall()
    conn.close()
    ticket_items = [(f"ticket-{r['TICKET']}", "tickets",
                     f"Issue: {r['ISSUE_TYPE']}\nDescription: {r['DESCRIPTION']}\nResolution: {r['RESOLUTION']}")
                    for r in rows]

    reader = PdfReader(PDF_PATH)
    pdf_items = []
    for i, page in enumerate(reader.pages):
        text = (page.extract_text() or "").strip()
        if i == 0 or len(text) < 300:
            continue
        pdf_items.append((f"pdf-page-{i}", "telecom_pdf", text))   # 0-based, PyPDFLoader jaisa
    return faq_items, ticket_items, pdf_items


def generate_questions(llm):
    if os.path.exists(QUESTIONS_PATH):
        print(f"Using cached questions: {QUESTIONS_PATH}")
        return load_json(QUESTIONS_PATH, [])

    rng = random.Random(SEED)
    faq_items, ticket_items, pdf_items = load_source_items()

    def pick(items, n):
        return rng.sample(items, n) if len(items) >= n else [rng.choice(items) for _ in range(n)]

    plan = pick(faq_items, N_FAQ) + pick(ticket_items, N_TICKET) + pick(pdf_items, N_PDF)
    done = load_json(GEN_PARTIAL, {})
    chain = ChatPromptTemplate.from_template(GEN_PROMPT) | llm | JsonOutputParser()

    for n, (doc_id, collection, text) in enumerate(plan, start=1):
        qid = f"GEN-{n:03d}"
        if qid in done:
            continue
        out = with_retry(lambda: chain.invoke({"text": text[:3000]}), f"gen {n}")
        if not out:
            continue
        done[qid] = {"id": qid, "gold_collection": collection, "gold_doc_id": doc_id,
                     "user_input": out["question"].strip(), "reference": out["answer"].strip()}
        save_json(GEN_PARTIAL, done)                      # har question ke baad save
        print(f"[gen {n}/50] {doc_id}: {out['question'][:80]}")
        time.sleep(2)

    rows = [done[k] for k in sorted(done)]
    if len(rows) == len(plan):
        save_json(QUESTIONS_PATH, rows)
        print(f"Saved {len(rows)} questions -> {QUESTIONS_PATH}")
    return rows


# ------------------------------------------------------------------ pipeline
def doc_id_of(doc, collection):
    m = doc.metadata
    if collection == "faq":
        return f"faq-{m.get('faq_id')}"
    if collection == "tickets":
        return f"ticket-{m.get('ticket_id')}"
    return f"pdf-page-{m.get('page')}"


def run_pipeline(rows, llm):
    router = build_router()
    retrievers = build_retrievers()
    prompt = ChatPromptTemplate.from_messages([("system", SYSTEM_PROMPT), ("human", "{question}")])
    answer_chain = prompt | llm | StrOutputParser()

    cache = load_json(PIPE_CACHE, {})
    for n, r in enumerate(rows, start=1):
        if r["id"] in cache:
            continue
        q = r["user_input"]
        try:
            sources, fallback = route(router, q)
        except Exception as e:
            if is_daily_limit(e):
                raise DailyLimit("router")
            raise
        docs, ids = [], []
        for s in sources:
            for d in retrievers[s].invoke(q):
                d.metadata["source"] = s
                docs.append(d)
                ids.append(doc_id_of(d, s))

        response = with_retry(
            lambda: answer_chain.invoke({"context": format_docs(docs), "question": q}), f"answer {n}")
        if response is None:
            continue

        cache[r["id"]] = {
            **r,
            "routed_sources": sources, "router_fallback": fallback,
            "retrieved_ids": ids,
            "retrieved_contexts": [d.page_content for d in docs],
            "response": response,
            "route_ok": r["gold_collection"] in sources,
            "hit": r["gold_doc_id"] in ids,
        }
        save_json(PIPE_CACHE, cache)
        print(f"[rag {n}/{len(rows)}] route_ok={cache[r['id']]['route_ok']} hit={cache[r['id']]['hit']}")
        time.sleep(2)
    return [cache[r["id"]] for r in rows if r["id"] in cache]


# --------------------------------------------------------------------- ragas
def score_with_ragas(results):
    judge = LangchainLLMWrapper(make_llm())                     # judge = same MODEL
    emb = LangchainEmbeddingsWrapper(HuggingFaceEmbeddings(model_name=EMBED_MODEL))
    metrics = [Faithfulness(), ResponseRelevancy(strictness=1), LLMContextRecall()]
    if INCLUDE_CONTEXT_PRECISION:
        metrics.append(LLMContextPrecisionWithReference())

    done = pd.read_csv(SCORES_PARTIAL) if os.path.exists(SCORES_PARTIAL) else pd.DataFrame()
    done_ids = set(done["id"]) if len(done) else set()
    todo = [r for r in results if r["id"] not in done_ids]

    for i in range(0, len(todo), CHUNK):
        chunk = todo[i:i + CHUNK]
        ds = EvaluationDataset.from_list([
            {"user_input": r["user_input"], "retrieved_contexts": r["retrieved_contexts"],
             "response": r["response"], "reference": r["reference"]} for r in chunk])
        res = evaluate(dataset=ds, metrics=metrics, llm=judge, embeddings=emb,
                       run_config=RunConfig(max_workers=1, timeout=240, max_retries=3))
        df = res.to_pandas()
        num = [c for c in df.columns if df[c].dtype.kind == "f"]
        if num and df[num].isna().all().all():
            raise DailyLimit("ragas (saare scores NaN aaye, limit ya error)")
        df.insert(0, "id", [r["id"] for r in chunk])
        keep = ["id"] + num
        done = pd.concat([done, df[keep]], ignore_index=True)
        done.to_csv(SCORES_PARTIAL, index=False)
        print(f"[ragas] {len(done)}/{len(results)} questions scored")
    return done


# ---------------------------------------------------------------------- main
def main():
    llm = make_llm()
    try:
        rows = generate_questions(llm)
        if len(rows) < N_FAQ + N_TICKET + N_PDF:
            print(f"Sirf {len(rows)}/50 questions bane. Dobara run karo.")
            return
        results = run_pipeline(rows, llm)
        if len(results) < len(rows):
            print(f"RAG answers {len(results)}/{len(rows)} hue. Dobara run karo.")
            return
        scores = score_with_ragas(results)
    except DailyLimit as e:
        print(f"\n>>> Groq daily token limit aa gayi ({e}). Progress save hai.")
        print(">>> Limit reset hone ke baad (ya Dev tier lekar) wahi command dobara chalao.")
        return

    meta = pd.DataFrame([{k: r[k] for k in ["id", "gold_collection", "gold_doc_id", "routed_sources",
                                            "router_fallback", "retrieved_ids", "route_ok", "hit"]}
                         for r in results])
    full = meta.merge(scores, on="id", how="left")
    full.to_csv(RESULTS_CSV, index=False)

    num = [c for c in scores.columns if c != "id"]
    print("\n================ SUMMARY (n=%d, model=%s) ================" % (len(full), MODEL))
    print(f"Routing accuracy  : {full['route_ok'].mean():.2%}")
    print(f"Retrieval hit-rate: {full['hit'].mean():.2%}")
    print(full[num].mean().round(3).to_string())
    print("\nPer collection:")
    print(full.groupby("gold_collection")[["route_ok", "hit"] + num].mean().round(3).to_string())
    print(f"\nSaved -> {RESULTS_CSV}")


if __name__ == "__main__":
    main()
