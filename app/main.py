from fastapi import FastAPI, HTTPException
from contextlib import asynccontextmanager
from models import QuestionRequest, AnswerResponse, DocumentResponse, IngestResponse
from ingestion import run_ingestion
from rag_chain import build_rag_chain, ask
from config import settings


chain = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global chain
    try:
        chain = build_rag_chain()
        print("[OK] Vector store cargada y chain lista.")
    except FileNotFoundError as e:
        print(f"[WARN] {e}")
    yield


app = FastAPI(
    title=settings.app_title,
    version=settings.app_version,
    lifespan=lifespan,
)


@app.get("/health")
def health():
    return {"status": "ok", "chain_ready": chain is not None}


@app.post("/ingest", response_model=IngestResponse)
def ingest():
    try:
        doc_count, chunk_count = run_ingestion()
        global chain
        chain = build_rag_chain()
        return IngestResponse(
            message="Ingesta completada exitosamente.",
            documents_indexed=doc_count,
            chunks_created=chunk_count,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/ask", response_model=AnswerResponse)
def ask_question(req: QuestionRequest):
    if chain is None:
        raise HTTPException(
            status_code=503,
            detail="El chain no está listo. Ejecuta /ingest primero.",
        )
    if not req.question.strip():
        raise HTTPException(status_code=400, detail="La pregunta no puede estar vacía.")

    answer, context_docs = ask(req.question, chain)

    sources = [
        DocumentResponse(
            content=doc.page_content,
            metadata=doc.metadata,
        )
        for doc in context_docs
    ]

    return AnswerResponse(answer=answer, sources=sources)
