"""
Query Processor

Main entry point for processing user queries through the LangGraph workflow.
"""

import logging
from services.chatbot.state import ChatState
from services.chatbot.tool_executor import execute_tool_call
from services.chatbot.query_orchestrator import orchestrate_query_processing

logger = logging.getLogger(__name__)


async def process_query(
    state: ChatState,
    llm_with_tools,
    llm
) -> ChatState:
    """
    Process user query with single system prompt and function calling.
    
    Args:
        state: Current chat state
        llm_with_tools: LLM instance with tools bound
        llm: Base LLM instance for final response
        
    Returns:
        Updated chat state
    """
    try:
        user_message_content = state.get("messages", [])[-1]
        message_str = user_message_content.content if hasattr(user_message_content, 'content') else str(user_message_content)
        logger.info(f"Processing user message: '{message_str[:100]}'")
        
        state = await orchestrate_query_processing(
            state,
            llm_with_tools,
            llm,
            execute_tool_call
        )
        
        logger.info("Query processed successfully")
        
    except Exception as e:
        logger.error(f"Error processing query: {str(e)}")
        state["final_response"] = "I apologize, but I'm having trouble processing your request. Could you try rephrasing your question?"
        state["wardrobe_items"] = []
    
    return state

