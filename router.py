from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from langchain_groq import ChatGroq

# Change the model here only. The app, router and evaluation all use this.
MODEL = "openai/gpt-oss-20b"

VALID_SOURCES = ["faq", "tickets", "telecom_pdf"]

ROUTER_PROMPT = """You are a router for a telecom customer-care assistant.
Decide which knowledge sources must be searched to answer the customer's question.

Sources:
- faq: official policy and account answers: plans and promos, bills and charges (extra or duplicate charges, refunds), roaming rates, bundles and day passes, data balance and usage limits, account verification and security, how to enable a feature (VoLTE, Wi-Fi calling, roaming), how to contact support, reporting an outage, network status
- tickets: real past customer problems and their step-by-step fixes: no signal, slow or no data, dropped calls, SMS not working, SIM not detected or not activating, network outages, troubleshooting steps
- telecom_pdf: background guide explanations: how networks and services work, speeds and technologies, SIM types, PIN/PUK, SIM swap fraud, emergency calls, device settings

Rules:
- Something is broken or not working -> include tickets. Also include faq if a plan, bill, roaming or account rule could matter.
- A bill, charge, refund, plan or roaming-rate question -> faq.
- "What is..." or "How does ... work" -> telecom_pdf. Include faq too if it is about a plan or charge.
- The sources overlap. If the question could be answered from more than one source, return all of them. Prefer an extra source over missing the right one.

Return ONLY a JSON object like: {{"sources": ["faq"]}}
Do not write any explanation, reasoning or extra text. Output the JSON object and nothing else.
"""


def build_router():
    prompt = ChatPromptTemplate.from_messages(
        [("system", ROUTER_PROMPT), ("human", "{question}")]
    )
    llm = ChatGroq(model=MODEL, temperature=0, max_retries=4)
    return prompt | llm | JsonOutputParser()


def route(router, question: str, verbose: bool = False):
    """Return (sources, used_fallback). If the router output is bad, search all sources."""
    try:
        raw = router.invoke(question)["sources"]
        if isinstance(raw, str):
            raw = [raw]
        sources = [s for s in dict.fromkeys(raw) if s in VALID_SOURCES]
    except Exception as e:
        if verbose:
            print("ROUTER ERROR:", repr(e)[:200])
        sources = []

    if not sources:
        return list(VALID_SOURCES), True
    return sources, False


if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv()

    router = build_router()
    for q in [
        "What are the roaming charges?",
        "My mobile data is not working, what should I do?",
        "How do I activate my new SIM card?",
        "I see two identical charges on my bill, can I get a refund?",
    ]:
        print(q, "->", route(router, q, verbose=True))