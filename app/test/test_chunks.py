
from app.ingestion.loader import DocumentLoader
from app.ingestion.parser import DocumentParser
from app.ingestion.cleaner import DocumentCleaner
from app.ingestion.chunker import DocumentChunker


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

    print(f"Total chunks: {len(chunks)}")

    for chunk in chunks:

        print("\n--------------------")

        print("Chunk ID:", chunk.chunk_id)

        print("Text:", chunk.text)

        print("Metadata:", chunk.metadata)


if __name__ == "__main__":
    main()
