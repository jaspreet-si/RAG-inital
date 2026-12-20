from abc import ABC, abstractmethod
from typing import Any


class BaseVectorStore(ABC):

    @abstractmethod
    def connect(self) -> None:
        """Connect to the vector store."""
        pass

    @abstractmethod
    def add_documents(
        self,
        document:list[str],
        ids:list[str],
        embeddings:list[list[float]],
        metadatas:list[dict[str,Any]]
    ):
        pass

    @abstractmethod
    def similarity_search(
        self,
        query_embedding:list[list[float]],
        top_k:int=3) -> list[dict[str,any]]:
        pass
