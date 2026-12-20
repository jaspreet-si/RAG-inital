
from app.vector_store.factory import get_vector_store


def main():

    # Get vector database instance
    vector_store = get_vector_store(
        "chroma",
        collection_name="test_vector_db_3d"
    )

    # Connect to database
    vector_store.connect()

    # Sample data (dummy embeddings for testing)
    documents = [
        "Python is a programming language.",
        "FastAPI is a Python web framework."
    ]

    embeddings = [
        [0.1, 0.2, 0.3],
        [0.4, 0.5, 0.6]
    ]

    metadatas = [
        {"source": "python.txt"},
        {"source": "fastapi.txt"}
    ]

    ids = ["doc_1", "doc_2"]

    # Store documents
    vector_store.add_documents(
        documents=documents,
        embeddings=embeddings,
        metadatas=metadatas,
        ids=ids
    )

    print("Documents stored successfully!")

    # Search
    query_embedding = [0.1, 0.2, 0.3]

    results = vector_store.similarity_search(
        query_embedding=query_embedding,
        top_k=2
    )

    for result in results:
        print(result)


if __name__ == "__main__":
    main()
