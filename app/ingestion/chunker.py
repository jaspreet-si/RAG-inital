
from dataclasses import dataclass

from app.ingestion.cleaner import CleanedDocument

from langchain_text_splitters import RecursiveCharacterTextSplitter
@dataclass
class DocumentChunk:
    chunk_id: str
    text: str
    metadata: dict



class DocumentChunker:

    def __init__(
        self,
        chunk_size: int = 500,
        chunk_overlap: int = 100
    ):

        if chunk_size <= 0:
            raise ValueError("Chunk size must be positive")

        if chunk_overlap < 0:
            raise ValueError("Chunk overlap cannot be negative")

        if chunk_overlap >= chunk_size:
            raise ValueError(
                "Chunk overlap must be smaller than chunk size"
            )

        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def chunk(
        self,
        document: CleanedDocument
    ) -> list[DocumentChunk]:

        text = document.text

        chunks = []

        start = 0
        chunk_index = 0

        step = self.chunk_size - self.chunk_overlap

        while start < len(text):

            end = start + self.chunk_size

            chunk_text = text[start:end].strip()

            if chunk_text:

                chunk = DocumentChunk(
                    chunk_id=f"{document.file_name}_{chunk_index}",
                    text=chunk_text,
                    metadata={
                        "source": document.file_name,
                        "file_path": document.file_path,
                        "chunk_index": chunk_index
                    }
                )

                chunks.append(chunk)

                chunk_index += 1

            start += step

        return chunks


class RecursiveChunker:

    def __init__(
        self,
        chunk_size: int = 500,
        chunk_overlap: int = 100
    ):

        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            separators=[
                "\n\n",
                "\n",
                ". ",
                " ",
                ""
            ],
            length_function=len,
            keep_separator=True
        )

    def chunk(
        self,
        document: CleanedDocument
    ) -> list[DocumentChunk]:

        texts = self.splitter.split_text(document.text)

        chunks = []

        for index, text in enumerate(texts):

            chunks.append(
                DocumentChunk(
                    chunk_id=f"{document.file_name}_{index}",
                    text=text,
                    metadata={
                        "source": document.file_name,
                        "file_path": document.file_path,
                        "chunk_index": index
                    }
                )
            )

        return chunks