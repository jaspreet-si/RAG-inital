
from app.ingestion.loader import DocumentLoader
from app.ingestion.parser import DocumentParser
from app.ingestion.cleaner import DocumentCleaner
from app.ingestion.chunker import DocumentChunker
from app.ingestion.embedder import DocumentEmbedder
from app.ingestion.metadata import MetadataGenerator
from app.ingestion.indexer import DocumentIndexer

from app.vector_store.factory import get_vector_store


def main():

    # 1. Load document
    loader = DocumentLoader()
    document = loader.load("/home/ubuntu/Desktop/RAG-Practice/rag/app/test//sample.txt")

    # 2. Parse document
    parser = DocumentParser()
    parsed_document = parser.parse(document)

    # 3. Clean document
    cleaner = DocumentCleaner()
    cleaned_document = cleaner.clean(parsed_document)

    # 4. Chunk document
    chunker = DocumentChunker(
        chunk_size=100,
        chunk_overlap=20
    )
    chunks = chunker.chunk(cleaned_document)

    # 5. Generate embeddings
    embedder = DocumentEmbedder()
    embeddings = embedder.embed(chunks)

    # 6. Generate metadata
    metadata_generator = MetadataGenerator()
    metadatas = metadata_generator.generate(chunks)

    # 7. Connect to vector database
    vector_store = get_vector_store("chroma")
    vector_store.connect()

    # 8. Index documents
    indexer = DocumentIndexer(vector_store)

    indexer.index(
        chunks=chunks,
        embeddings=embeddings,
        metadatas=metadatas
    )

    # 9. Verify stored data using similarity search
    query = "What is Python?"

    query_embedding = embedder.model.encode(
        [query],
        normalize_embeddings=True
    ).tolist()[0]

    results = vector_store.similarity_search(
        query_embedding=query_embedding,
        top_k=3
    )

    print("\nRetrieved Results:")

    for result in results:
        print("\nDocument:", result["document"])
        print("Metadata:", result["metadata"])
        print("Distance:", result["distance"])


if __name__ == "__main__":
    main()
