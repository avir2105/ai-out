"""
Response Generator

Handles generation of LLM responses with wardrobe context.
"""

from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain.schema import HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from typing import List, Dict, Optional
from config import settings
from services.system_prompts import (
    get_fashion_assistant_system_prompt,
    get_wardrobe_search_context_prompt
)


async def generate_final_response(
    llm: ChatGoogleGenerativeAI,
    messages: List,
    system_prompt: str,
    wardrobe_items: List[Dict],
    selected_items: Dict,
    recent_history: List
) -> str:
    """
    Generate final response with wardrobe context.
    
    Args:
        llm: Language model instance
        messages: Conversation messages
        system_prompt: System prompt for the LLM
        wardrobe_items: Found wardrobe items
        selected_items: Currently selected items
        recent_history: Recent conversation history
        
    Returns:
        Generated response text
    """
    # Get wardrobe context
    wardrobe_context = get_wardrobe_search_context_prompt(wardrobe_items)
    
    # Include selected items context
    selected_context = ""
    if selected_items.get('top'):
        top = selected_items['top']
        selected_context = f"\n\n**Currently Selected:**\n- Top: {top.get('category')} - {top.get('color', 'N/A')} ({top.get('style', 'N/A')})"
    
    # Get user query
    user_query = messages[-1].content if hasattr(messages[-1], 'content') else str(messages[-1])
    
    # Combine content
    combined_content = f"""User query: {user_query}

{wardrobe_context}{selected_context}

IMPORTANT REMINDER: 
- You must ONLY present the items listed above
- Use their EXACT category, color, style, and description
- DO NOT invent any items or descriptions
- Present them in the same order as listed (Option 1, Option 2, etc.)"""
    
    # Generate response
    final_prompt = ChatPromptTemplate.from_messages([
        SystemMessage(content=system_prompt),
        MessagesPlaceholder(variable_name="history"),
        HumanMessage(content=combined_content)
    ])
    
    final_chain = final_prompt | llm
    final_response = await final_chain.ainvoke({"history": recent_history})
    
    return final_response.content


def generate_no_items_response(original_response: Optional[str]) -> str:
    """
    Generate response when no wardrobe items are found.
    
    Args:
        original_response: Original LLM response
        
    Returns:
        Fallback response message
    """
    return "Your wardrobe seems to not have what you are searching for."

