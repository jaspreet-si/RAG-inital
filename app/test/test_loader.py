from app.ingestion.loader import DocumentLoader
def main():

    loader = DocumentLoader()

    document = loader.load("/home/ubuntu/Desktop/RAG-Practice/rag/app/test//sample.txt")

    print("File Name:", document.file_name)
    print("File Type:", document.file_type)
    print("File Path:", document.file_path)
    print("Content:", document.content)


if __name__ == "__main__":
    main()
