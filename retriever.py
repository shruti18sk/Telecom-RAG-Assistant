from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_core.runnables import RunnableLambda
from langchain_core.documents import Document

from router import build_router, route

CHROMA_DIR = "chroma_store"
EMBED_MODEL = "sentence-transformers/all-MiniLM-L6-v2"


def build_retrievers(k_faq: int = 3, k_tickets: int = 3, k_pdf: int = 3) -> dict:
    """Create one retriever for each ChromaDB collection."""
    embeddings = HuggingFaceEmbeddings(model_name=EMBED_MODEL)

    def make(collection_name: str, k: int):
        store = Chroma(
            collection_name=collection_name,
            embedding_function=embeddings,
            persist_directory=CHROMA_DIR,
        )
        return store.as_retriever(search_kwargs={"k": k})

    return {
        "faq": make("faq", k_faq),
        "tickets": make("tickets", k_tickets),
        "telecom_pdf": make("telecom_pdf", k_pdf),
    }


def build_retriever(k_faq: int = 3, k_tickets: int = 3, k_pdf: int = 3) -> RunnableLambda:
    retrievers = build_retrievers(k_faq, k_tickets, k_pdf)
    router = build_router()

    def retrieve(query: str) -> list[Document]:
        sources, used_fallback = route(router, query, verbose=True)
        print("\nROUTED SOURCES:", sources, "(fallback)" if used_fallback else "")

        docs = []
        for source in sources:
            if source not in retrievers:
                continue
            for doc in retrievers[source].invoke(query):
                doc.metadata["source"] = source
                docs.append(doc)

        print("TOTAL RETRIEVED DOCUMENTS:", len(docs))
        return docs

    return RunnableLambda(retrieve)
