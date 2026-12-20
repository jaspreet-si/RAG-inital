
from app.ingestion.loader import DocumentLoader
from app.ingestion.parser import DocumentParser
from app.ingestion.cleaner import DocumentCleaner
from app.ingestion.chunker import DocumentChunker
from app.ingestion.embedder import DocumentEmbedder


def main():

    # 1. Load
    loader = DocumentLoader()
    document = loader.load("/home/ubuntu/Desktop/RAG-Practice/rag/app/test//sample.txt")

    # 2. Parse
    parser = DocumentParser()
    parsed_document = parser.parse(document)

    # 3. Clean
    cleaner = DocumentCleaner()
    cleaned_document = cleaner.clean(parsed_document)

    # 4. Chunk
    chunker = DocumentChunker(
        chunk_size=100,
        chunk_overlap=20
    )
    chunks = chunker.chunk(cleaned_document)

    # 5. Generate embeddings
    embedder = DocumentEmbedder()

    embeddings = embedder.embed(chunks)

    print("Total chunks:", len(chunks))
    print("Total embeddings:", len(embeddings))

    for index, embedding in enumerate(embeddings):

        print(f"\nChunk {index}")

        print("Embedding dimensions:", len(embedding))

        print("First 5 values:", embedding[:5])


if __name__ == "__main__":
    main()
