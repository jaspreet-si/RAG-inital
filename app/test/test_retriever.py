from app.ingestion.embedder import DocumentEmbedder
from app.retrieval.retriever import DocumentRetriever
from app.vector_store.factory import get_vector_store


def main():

    # Step 1: Initialize vector store
    vector_store = get_vector_store("chroma")

    # Step 2: Initialize embedding model
    embedder = DocumentEmbedder()

    # Step 3: Initialize retriever
    retriever = DocumentRetriever(
        vector_store=vector_store,
        embedder=embedder
    )

    # Step 4: Search documents
    query = "What is Python?"

    results = retriever.retrieve(
        query=query,
        top_k=3
    )

    # Step 5: Display results
    print("\nRetrieved Documents:")

    for index, result in enumerate(results, start=1):

        print(f"\nResult {index}")
        print("Document:", result["document"])
        print("Metadata:", result["metadata"])
        print("Distance:", result["distance"])


if __name__ == "__main__":
    main()