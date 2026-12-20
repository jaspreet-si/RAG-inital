from app.ingestion.embedder import DocumentEmbedder
from app.retrieval.retriever import DocumentRetriever
from app.vector_store.factory import get_vector_store

from app.services.llm import LLMService
from app.services.prompt import PromptBuilder
from app.services.rag_pipeline import RAGPipeline


def main():

    # Initialize dependencies
    vector_store = get_vector_store("chroma")

    embedder = DocumentEmbedder()

    retriever = DocumentRetriever(
        vector_store=vector_store,
        embedder=embedder
    )

    llm = LLMService()
    prompt_builder = PromptBuilder()

    # Initialize RAG pipeline
    rag = RAGPipeline(
        retriever=retriever,
        llm=llm,
        prompt_builder=prompt_builder
    )

    # Ask a question
    result = rag.ask(
        query="What is Python?",
        top_k=3
    )

    print("\nQuestion:")
    print(result["question"])

    print("\nAnswer:")
    print(result["answer"])

    print("\nSources:")
    for source in result["sources"]:
        print(source)


if __name__ == "__main__":
    main()