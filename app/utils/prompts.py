from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder


def build_rag_prompt() -> ChatPromptTemplate:
    return ChatPromptTemplate.from_messages(
        [
            (
                "system",
                """
You are a helpful RAG assistant.

Rules:
1. Answer only using the provided context.
2. If the context does not contain the answer, say you do not know.
3. Be concise and clear.
4. Do not invent facts.
5. Use the conversation history only to keep track of context and follow-up questions.
""".strip(),
            ),
            MessagesPlaceholder(variable_name="chat_history", optional=True),
            (
                "human",
                """
Question:
{question}

Context:
{context}

Answer:
""".strip(),
            ),
        ]
    )
