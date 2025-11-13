"""
Graph Builder

Builds the LangGraph state machine for chat processing.
"""

from langgraph.graph import StateGraph, END
from services.chatbot.state import ChatState
from services.chatbot.query_processor import process_query


def build_chat_graph(llm_with_tools, llm):
    """
    Build the simplified LangGraph state machine.
    
    Args:
        llm_with_tools: LLM instance with tools bound
        llm: Base LLM instance
        
    Returns:
        Compiled LangGraph
    """
    async def process_query_wrapper(state: ChatState) -> ChatState:
        """Wrapper to pass LLM instances to process_query"""
        return await process_query(state, llm_with_tools, llm)
    
    workflow = StateGraph(ChatState)
    
    # Add single node for processing
    workflow.add_node("process_query", process_query_wrapper)
    
    # Set entry point
    workflow.set_entry_point("process_query")
    
    # Add edge to end
    workflow.add_edge("process_query", END)
    
    return workflow.compile()

