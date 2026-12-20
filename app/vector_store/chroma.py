from app.vector_store.base import BaseVectorStore
from typing import Any
import chromadb

class ChromaDB(BaseVectorStore):
    def __init__(self,
                 collection_name:str = 'documents_minilm_l6_v2'):
        self.collection_name = collection_name
        self.client = None
        self.collection = None


    def connect(self):
        self.client  = chromadb.PersistentClient(
            path = "./chromadb_data"
        )

        self.collection = self.client.get_or_create_collection(
            name = self.collection_name,
            metadata={"hnsw:space":"cosine"}

        )

        print("connected to chromaDB successfully")

    
    def add_documents(
        self,
        documents: list[str],
        embeddings: list[list[float]],
        metadatas: list[dict[str, Any]],
        ids: list[str],
    ) -> None:

        if self.collection is None:
            raise RuntimeError("Vector database is not connected")

        if not (
            len(documents) == len(embeddings)
            == len(metadatas) == len(ids)
        ):
            raise ValueError("All input lists must have equal length")

        if not documents:
            return

        self.collection.upsert(
            ids=ids,
            documents=documents,
            embeddings=embeddings,
            metadatas=metadatas
        )



    def similarity_search(
            self,
            query_embedding:list[float],
            top_k:int = 3
    ) -> list[dict[str,Any]]:
        if self.collection is None:
                    raise RuntimeError("Vector database is not connected")

        results = self.collection.query(
             query_embeddings=[query_embedding],
             n_results=top_k
        )


        # print("vector DB collection result : ",results)

        # return results
        return [
             {
                "id": results["ids"][0][i],
                "document": results["documents"][0][i],
                "metadata": results["metadatas"][0][i],
                "distance": results["distances"][0][i]

             }
             for i in range(len(results["ids"][0]))
        ]