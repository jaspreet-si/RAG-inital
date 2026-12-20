class PromptBuilder:

    def build(
        self,
        query: str,
        retrieved_documents: list[dict]
    ) -> str:

        context = "\n\n".join(
            result["document"]
            for result in retrieved_documents
        )

        prompt = f"""
You are a helpful AI assistant.

Answer the user's question using only the provided context.

If the answer is not available in the context,
clearly say that you don't have enough information.

Context:
{context}

Question:
{query}

Answer:
"""

        return prompt