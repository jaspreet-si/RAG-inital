from app.vector_store.chroma import ChromaDB
from app.vector_store.base import BaseVectorStore

def get_vector_store(
        provider : str = 'chroma',
        collection_name: str = 'documents_minilm_l6_v2'
) -> BaseVectorStore:

    if provider == 'chroma':
        return ChromaDB(collection_name=collection_name)

    raise ValueError(
         f"Unsupported vector database: {provider}"
    )

