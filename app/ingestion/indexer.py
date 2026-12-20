
from app.ingestion.chunker import DocumentChunk
from app.vector_store.base import BaseVectorStore


class DocumentIndexer:

    def __init__(self, vector_store: BaseVectorStore):
        self.vector_store = vector_store

    def index(
        self,
        chunks: list[DocumentChunk],
        embeddings: list[list[float]],
        metadatas: list[dict]
    ) -> None:

        if not (
            len(chunks) == len(embeddings) == len(metadatas)
        ):
            raise ValueError(
                "Chunks, embeddings and metadata must have equal length"
            )

        if not chunks:
            return

        documents = [chunk.text for chunk in chunks]

        ids = [chunk.chunk_id for chunk in chunks]

        self.vector_store.add_documents(
            documents=documents,
            embeddings=embeddings,
            metadatas=metadatas,
            ids=ids
        )

        print(f"Successfully indexed {len(chunks)} chunks")
