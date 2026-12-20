from app.ingestion.embedder import DocumentEmbedder
from app.vector_store.base import BaseVectorStore


class DocumentRetriever:
    def __init__(
        self,
        vector_store: BaseVectorStore,
        embedder: DocumentEmbedder
    ):
        self.vector_store = vector_store
        self.embedder = embedder

        self.vector_store.connect()

    def retrieve(
        self,
        query: str,
        top_k: int = 3
    ) -> list[dict]:

        if not query.strip():
            raise ValueError("Query cannot be empty")

        if top_k <= 0:
            raise ValueError("top_k must be greater than zero")

        # Step 1: Convert user query into embedding
        query_embedding = self.embedder.embed_query(query)

        # Step 2: Search similar vectors in vector database
        results = self.vector_store.similarity_search(
            query_embedding=query_embedding,
            top_k=top_k
        )

        # Step 3: Return relevant document chunks
        return results