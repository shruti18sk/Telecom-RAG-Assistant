from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from langchain_groq import ChatGroq

ROUTER_PROMPT = """You are a router for a telecom support assistant.
Pick which sources are needed to answer the customer's question.

Sources:
- faq: general policy, plans, charges, how-to questions
- tickets: past resolved problems (network, data, calls not working) with step-by-step fixes
- telecom_pdf: detailed guide (SIM activation, device setup, services explained)

Return ONLY JSON like: {{"sources": ["faq"]}}
You may pick more than one source. Pick at least one.
"""

def build_router():
    prompt = ChatPromptTemplate.from_messages(
        [("system", ROUTER_PROMPT), ("human", "{question}")]
    )
    llm = ChatGroq(model="qwen/qwen3.8-27b", temperature=0, reasoning_format="parsed")
    return prompt | llm | JsonOutputParser()


if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv()

    router = build_router()
    for q in [
        "What are the roaming charges?",
        "My mobile data is not working, what should I do?",
        "How do I activate my new SIM card?",
    ]:
        print(q, "->", router.invoke(q))