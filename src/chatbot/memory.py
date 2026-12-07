from langgraph.checkpoint.memory import InMemorySaver


def get_memory():
    """
    Create an in-memory checkpoint saver.
    """

    memory = InMemorySaver()

    return memory