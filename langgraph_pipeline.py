# backend/langgraph_pipeline.py

from langgraph import StateGraph, State

from .rag_pipeline import get_answer

# Create a State for answering questions with RAG
def create_answer_state():
    state = State(name="AnswerState")

    # Define behavior when receiving a message
    @state.on_message
    def handle_message(message):
        # Use the RAG pipeline to get an answer
        answer = get_answer(message)
        # Return answer and transition to same state (stay in chat)
        return answer, state

    return state

# Create the chatbot StateGraph
def create_chatbot_graph():
    graph = StateGraph(name="KnowledgeBaseChatbot")
    answer_state = create_answer_state()
    graph.set_initial_state(answer_state)
    return graph

# Instantiate chatbot graph
chatbot_graph = create_chatbot_graph()

# API to handle message using LangGraph
def handle_message_via_graph(message: str) -> str:
    # Pass message to the graph and get response
    response = chatbot_graph.send_message(message)
    return response
