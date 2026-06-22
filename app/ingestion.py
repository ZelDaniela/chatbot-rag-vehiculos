import os
from langchain_community.document_loaders import TextLoader, DirectoryLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_chroma import Chroma
from config import settings


def load_documents(data_dir: str = None):
    if data_dir is None:
        data_dir = os.path.join(os.path.dirname(__file__), "..", "data")

    if not os.path.isdir(data_dir):
        raise NotADirectoryError(f"El directorio {data_dir} no existe.")

    loader = DirectoryLoader(
        data_dir,
        glob="**/*.txt",
        loader_cls=TextLoader,
        loader_kwargs={"encoding": "utf-8"},
    )
    docs = loader.load()

    if not docs:
        print(f"[WARN] No se encontraron documentos .txt en {data_dir}")
    return docs


def split_documents(docs, chunk_size: int = None, chunk_overlap: int = None):
    chunk_size = chunk_size or settings.chunk_size
    chunk_overlap = chunk_overlap or settings.chunk_overlap

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    return splitter.split_documents(docs)


def get_embedding_model():
    return OpenAIEmbeddings(model=settings.embedding_model)


def create_vector_store(chunks, persist_directory: str = None):
    persist_directory = persist_directory or settings.vector_store_path
    embeddings = get_embedding_model()

    os.makedirs(persist_directory, exist_ok=True)

    vector_store = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=persist_directory,
    )
    return vector_store


def load_vector_store(persist_directory: str = None):
    persist_directory = persist_directory or settings.vector_store_path

    if not os.path.isdir(persist_directory):
        raise FileNotFoundError(
            f"No se encontró la base vectorial en {persist_directory}. "
            "Ejecuta la ingesta primero."
        )

    embeddings = get_embedding_model()
    return Chroma(
        embedding_function=embeddings,
        persist_directory=persist_directory,
    )


def run_ingestion(data_dir: str = None):
    docs = load_documents(data_dir)
    chunks = split_documents(docs)
    create_vector_store(chunks)
    return len(docs), len(chunks)
