from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from langchain_groq import ChatGroq

ROUTER_PROMPT = """You are a router for a telecom support assistant.
Pick which sources are needed to answer the customer's question.

Sources:
- faq: short official answers about plans, charges, roaming, data balance, billing, and how to enable or change a phone or network feature or setting
- tickets: past customer problems (network, data, calls or SMS not working) with step-by-step fixes
- telecom_pdf: longer background explanations, such as SIM types, PIN/PUK codes and SIM swap fraud

If the question asks "how do I enable/turn on/set up" something, include faq.
If you are unsure, include more than one source.

Return ONLY a JSON object like: {{"sources": ["faq"]}}
Do not write any explanation, reasoning or extra text. Output the JSON object and nothing else.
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