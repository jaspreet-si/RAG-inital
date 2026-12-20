
from sentence_transformers import SentenceTransformer

from app.ingestion.chunker import DocumentChunk


class DocumentEmbedder:

    def __init__(
        self,
        model_name: str = "all-MiniLM-L6-v2"
    ):

        self.model = SentenceTransformer(model_name)

    def embed(
        self,
        chunks: list[DocumentChunk]
    ) -> list[list[float]]:

        if not chunks:
            return []

        texts = [chunk.text for chunk in chunks]

        embeddings = self.model.encode(
            texts,
            convert_to_numpy=True,
            normalize_embeddings=True
        )

        return embeddings.tolist()
    
    def embed_query(self, query: str) -> list[float]:
        if not query.strip():
            raise ValueError("Query cannot be empty")

        embedding = self.model.encode(
            query,
            normalize_embeddings=True
        )

        return embedding.tolist()