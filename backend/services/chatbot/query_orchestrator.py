"""
Query Orchestrator

Orchestrates the query processing workflow.
"""

from typing import Dict, List
from services.chatbot.state import ChatState
from services.chatbot.item_validator import validate_wardrobe_items
from services.chatbot.response_generator import generate_final_response, generate_no_items_response
from services.chatbot.llm_response import get_llm_response
from services.chatbot.tool_processor import process_tools_and_triggers
from services.system_prompts import get_fashion_assistant_system_prompt


async def orchestrate_query_processing(
    state: ChatState,
    llm_with_tools,
    llm,
    execute_tools_func
) -> ChatState:
    """
    Orchestrate the query processing workflow.
    
    Args:
        state: Current chat state
        llm_with_tools: LLM instance with tools bound
        llm: Base LLM instance
        execute_tools_func: Function to execute tool calls
        
    Returns:
        Updated chat state
    """
    # Extract state values
    messages = state.get("messages", [])
    user_context = state.get("user_context", {})
    user_id = state.get("user_id")
    selected_items = state.get("selected_items", {})
    
    # Get system prompt
    system_prompt = get_fashion_assistant_system_prompt(user_context)
    
    # Generate initial response with function calling
    response = await get_llm_response(messages, system_prompt, llm_with_tools)
    
    # Process tool calls and auto-triggers
    wardrobe_items, updated_selected, outfit_stage = await process_tools_and_triggers(
        response,
        user_id,
        messages,
        selected_items,
        execute_tools_func
    )
    
    # Generate final response
    if wardrobe_items:
        valid_items = validate_wardrobe_items(wardrobe_items)
        if not valid_items:
            # Only show wardrobe message if tools were actually called (wardrobe search was attempted)
            has_tool_calls = hasattr(response, 'tool_calls') and response.tool_calls
            if has_tool_calls:
                # Check if this was a "show my wardrobe" request
                user_message = messages[-1].content if hasattr(messages[-1], 'content') else str(messages[-1])
                user_message_lower = user_message.lower()
                wardrobe_show_keywords = [
                    "show me my wardrobe", "show my wardrobe", "show wardrobe",
                    "my wardrobe", "show me all my clothes", "all my clothes",
                    "what's in my wardrobe", "what is in my wardrobe"
                ]
                
                if any(keyword in user_message_lower for keyword in wardrobe_show_keywords):
                    state["final_response"] = "No items are there in your wardrobe."
                else:
                    state["final_response"] = "Your wardrobe seems to not have what you are searching for."
            else:
                # Use original LLM response for non-wardrobe queries
                state["final_response"] = response.content if response.content else "I'm here to help with your fashion needs!"
            state["wardrobe_items"] = []
            return state
        
        state["final_response"] = await generate_final_response(
            llm, messages, system_prompt, valid_items, updated_selected,
            messages[-7:-1] if len(messages) > 1 else []
        )
        state["wardrobe_items"] = valid_items
    else:
        # No wardrobe items found - check if this was a wardrobe search or general query
        has_tool_calls = hasattr(response, 'tool_calls') and response.tool_calls
        if has_tool_calls:
            # Tools were called but returned nothing - check if it was a "show wardrobe" request
            user_message = messages[-1].content if hasattr(messages[-1], 'content') else str(messages[-1])
            user_message_lower = user_message.lower()
            wardrobe_show_keywords = [
                "show me my wardrobe", "show my wardrobe", "show wardrobe",
                "my wardrobe", "show me all my clothes", "all my clothes",
                "what's in my wardrobe", "what is in my wardrobe",
                "just show me whatever is in my wardrobe"
            ]
            
            if any(keyword in user_message_lower for keyword in wardrobe_show_keywords):
                # Empty wardrobe
                state["final_response"] = "No items are there in your wardrobe."
            else:
                # Specific search returned nothing
                state["final_response"] = generate_no_items_response(
                    response.content if response.content else None
                )
        else:
            # No tools called - use original LLM response (e.g., for greetings, general questions)
            state["final_response"] = response.content if response.content else "I'm here to help with your fashion needs!"
        state["wardrobe_items"] = []
    
    # Update state
    state["selected_items"] = updated_selected
    state["outfit_stage"] = outfit_stage
    
    return state

