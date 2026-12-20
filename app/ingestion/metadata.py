
from uuid import uuid4

from app.ingestion.chunker import DocumentChunk


class MetadataGenerator:

    def generate(
        self,
        chunks: list[DocumentChunk]
    ) -> list[dict]:

        document_id = str(uuid4())

        metadatas = []

        for chunk in chunks:

            metadata = {
                "document_id": document_id,
                "source": chunk.metadata["source"],
                "file_path": chunk.metadata["file_path"],
                "chunk_id": chunk.chunk_id,
                "chunk_index": chunk.metadata["chunk_index"],
            }

            metadatas.append(metadata)

        return metadatas
