from pydantic import BaseModel


class QuestionRequest(BaseModel):
    question: str


class DocumentResponse(BaseModel):
    content: str
    metadata: dict


class AnswerResponse(BaseModel):
    answer: str
    sources: list[DocumentResponse]


class IngestResponse(BaseModel):
    message: str
    documents_indexed: int
    chunks_created: int
