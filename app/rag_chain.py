from langchain_openai import ChatOpenAI
from langchain.chains import create_retrieval_chain
from langchain.chains.combine_documents import create_stuff_documents_chain
from langchain_core.prompts import ChatPromptTemplate
from config import settings
from ingestion import load_vector_store


SYSTEM_PROMPT = """
Eres un asistente experto en documentación técnica y catálogos de vehículos.
Usa exclusivamente el contexto proporcionado para responder la pregunta del usuario.

Contexto:
{context}

Si no encuentras la respuesta en el contexto, indica claramente que no tienes
información suficiente. No inventes datos ni uses conocimiento externo.

Responde en el mismo idioma de la pregunta.
"""


def build_rag_chain(vector_store=None):
    if vector_store is None:
        vector_store = load_vector_store()

    llm = ChatOpenAI(
        model=settings.openai_model,
        temperature=settings.temperature,
        max_tokens=settings.max_tokens,
    )

    prompt = ChatPromptTemplate.from_messages([
        ("system", SYSTEM_PROMPT),
        ("human", "{input}"),
    ])

    combine_docs_chain = create_stuff_documents_chain(llm, prompt)
    retrieval_chain = create_retrieval_chain(
        vector_store.as_retriever(search_kwargs={"k": settings.k_retrieval}),
        combine_docs_chain,
    )

    return retrieval_chain


def ask(question: str, chain=None):
    if chain is None:
        chain = build_rag_chain()

    result = chain.invoke({"input": question})
    return result["answer"], result["context"]
