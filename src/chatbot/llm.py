
from langchain_ollama import ChatOllama

from src.chatbot.config import OLLAMA_MODEL, OLLAMA_BASE_URL


def get_llm():
    """
    Create and return the local Ollama language model.
    """

    llm = ChatOllama(
        model=OLLAMA_MODEL,
        base_url=OLLAMA_BASE_URL,
        temperature=0.1,
        num_predict=400,
        repeat_penalty=1.15,
    )

    return llm
