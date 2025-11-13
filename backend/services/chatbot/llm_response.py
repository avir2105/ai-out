"""
LLM Response Generator

Handles generation of initial LLM responses with tool calling.
"""

from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain.schema import HumanMessage, SystemMessage
from typing import List


async def get_llm_response(messages: List, system_prompt: str, llm_with_tools):
    """
    Get initial LLM response with tool calls.
    
    Args:
        messages: Conversation messages
        system_prompt: System prompt for the LLM
        llm_with_tools: LLM instance with tools bound
        
    Returns:
        LLM response object
    """
    conversation_messages = [
        SystemMessage(content=system_prompt),
        MessagesPlaceholder(variable_name="history"),
        HumanMessage(content=messages[-1].content if hasattr(messages[-1], 'content') else str(messages[-1]))
    ]
    
    recent_history = messages[-7:-1] if len(messages) > 1 else []
    prompt = ChatPromptTemplate.from_messages(conversation_messages)
    chain = prompt | llm_with_tools
    return await chain.ainvoke({"history": recent_history})

