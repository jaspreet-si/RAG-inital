
from app.ingestion.loader import DocumentLoader
from app.ingestion.parser import DocumentParser
from app.ingestion.cleaner import DocumentCleaner
from app.ingestion.chunker import DocumentChunker
from app.ingestion.metadata import MetadataGenerator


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

    # 5. Generate metadata
    metadata_generator = MetadataGenerator()

    metadatas = metadata_generator.generate(chunks)

    for metadata in metadatas:
        print(metadata)


if __name__ == "__main__":
    main()
