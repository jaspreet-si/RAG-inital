
from app.ingestion.loader import DocumentLoader
from app.ingestion.parser import DocumentParser


def main():

    # Step 1: Load document
    loader = DocumentLoader()

    document = loader.load("/home/ubuntu/Desktop/RAG-Practice/rag/app/test//sample.txt")

    # Step 2: Parse document
    parser = DocumentParser()

    parsed_document = parser.parse(document)

    print("File:", parsed_document.file_name)

    print("\nExtracted Text:")
    print(parsed_document.text)


if __name__ == "__main__":
    main()
