from app.retrieval.retriever import DocumentRetriever
from app.services.llm import LLMService
from app.services.prompt import PromptBuilder


class RAGPipeline:

    def __init__(
        self,
        retriever: DocumentRetriever,
        llm: LLMService,
        prompt_builder: PromptBuilder
    ):
        self.retriever = retriever
        self.llm = llm
        self.prompt_builder = prompt_builder

    def ask(
        self,
        query: str,
        top_k: int = 3
    ) -> dict:

        # Step 1: Retrieve relevant document chunks
        retrieved_documents = self.retriever.retrieve(
            query=query,
            top_k=top_k
        )

        if not retrieved_documents:
            return {
                "question": query,
                "answer": "I couldn't find relevant information in the documents.",
                "sources": []
            }

        # Step 2: Build prompt
        prompt = self.prompt_builder.build(
            query=query,
            retrieved_documents=retrieved_documents
        )

        # Step 3: Generate answer
        answer = self.llm.generate(prompt)

        # Step 4: Return answer and sources
        return {
            "question": query,
            "answer": answer,
            "sources": [
                result["metadata"]
                for result in retrieved_documents
            ]
        }