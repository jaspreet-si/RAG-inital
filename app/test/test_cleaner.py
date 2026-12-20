
from app.ingestion.loader import DocumentLoader
from app.ingestion.parser import DocumentParser
from app.ingestion.cleaner import DocumentCleaner


def main():

    # Step 1: Load
    loader = DocumentLoader()
    document = loader.load("/home/ubuntu/Desktop/RAG-Practice/rag/app/test//sample.txt")

    # Step 2: Parse
    parser = DocumentParser()
    parsed_document = parser.parse(document)

    # Step 3: Clean
    cleaner = DocumentCleaner()
    cleaned_document = cleaner.clean(parsed_document)

    print("Cleaned Document:")
    print(cleaned_document.text)


if __name__ == "__main__":
    main()
