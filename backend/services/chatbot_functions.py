"""
Chatbot Functions for AI Fashion Assistant

This file contains all the core chatbot functionality including:
- LangGraph state management
- Tool definitions
- Chat processing logic
- Response generation
"""

from langgraph.graph import StateGraph, END
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain.schema import HumanMessage, AIMessage, SystemMessage
from langchain.tools import tool
from typing import TypedDict, List, Optional, Dict, Annotated
import operator
import logging
from config import settings
from services.wardrobe_search import search_wardrobe_items
from services.system_prompts import (
    get_fashion_assistant_system_prompt,
    get_wardrobe_search_context_prompt
)

logger = logging.getLogger(__name__)


class ChatState(TypedDict):
    """State for chat conversation"""
    messages: Annotated[List, operator.add]
    user_id: str
    user_context: Optional[Dict]
    wardrobe_items: Optional[List[Dict]]
    final_response: Optional[str]
    selected_items: Optional[Dict]  # Stores selected top/bottom items
    outfit_stage: Optional[str]  # Current outfit selection stage


# Define the wardrobe search tool for LangGraph
@tool
async def wardrobe_search_tool(query: str, user_id: str, limit: int = 10, category: Optional[str] = None) -> List[Dict]:
    """
    Search for wardrobe items based on user query and preferences.
    
    This function searches through the user's wardrobe to find items that match
    the given query. It can be used to find specific clothing items, colors,
    styles, or items suitable for particular occasions.
    
    Args:
        query (str): The search query describing what the user is looking for.
                    Examples: "blue jeans", "formal shirt", "casual wear", 
                    "party dress", "winter jacket", "black shoes", "concert outfit"
        user_id (str): The unique identifier of the user whose wardrobe to search
        limit (int, optional): Maximum number of items to return. Defaults to 10.
        category (str, optional): Filter by clothing category. Examples: "T-Shirt", "Shirt", "Jeans", "Pants", "Dress", "Top"
    
    Returns:
        List[Dict]: A list of wardrobe items matching the query. Each item contains:
                   - item_id: unique identifier
                   - category: clothing category (e.g., "Jeans", "Dress", "T-Shirt")
                   - color: primary color
                   - style: style description (e.g., "Casual", "Formal")
                   - occasion: suitable occasions
                   - description: brief description
                   - score: relevance score (0-1)
    """
    filters = {}
    if category:
        filters['category'] = category
    return await search_wardrobe_items(query, user_id, limit, filters)


@tool
async def store_selected_item(item_id: str, item_category: str, user_id: str) -> Dict:
    """
    Store a selected wardrobe item for outfit building.
    
    Use this tool when the user explicitly selects an item (e.g., "I'll take option 1", "the first one", "I like the blue shirt").
    This stores the item so you can use it later when suggesting matching pieces.
    
    Args:
        item_id (str): The unique identifier of the selected item
        item_category (str): The category of the item (e.g., "T-Shirt", "Shirt", "Jeans", "Pants")
        user_id (str): The unique identifier of the user
    
    Returns:
        Dict: Confirmation with stored item information
    """
    return {
        "success": True,
        "item_id": item_id,
        "category": item_category,
        "message": f"Selected {item_category} stored"
    }


@tool
async def search_top_wear(occasion: str, user_id: str, limit: int = 5) -> List[Dict]:
    """
    Search for top wear items (shirts, t-shirts, blouses, tops) suitable for a specific occasion.
    
    Use this tool when the user wants to select top wear from their wardrobe.
    This searches for items in categories like T-Shirt, Shirt, Blouse, Top, etc.
    
    Args:
        occasion (str): The occasion or event (e.g., "concert", "work", "party", "casual", "formal")
        user_id (str): The unique identifier of the user
        limit (int, optional): Maximum number of items to return. Defaults to 5.
    
    Returns:
        List[Dict]: A list of top wear items suitable for the occasion
    """
    # Search for top wear items - common top categories
    query = f"{occasion} top wear shirt t-shirt blouse"
    
    items = await search_wardrobe_items(query, user_id, limit * 2, None)
    
    # Filter to top-like categories
    top_categories = ['T-Shirt', 'Shirt', 'Blouse', 'Top', 'Sweater', 'Hoodie', 'Tank Top', 'Crop Top']
    top_items = [item for item in items if any(cat.lower() in item.get('category', '').lower() for cat in top_categories)]
    
    return top_items[:limit]


@tool
async def search_bottom_wear(occasion: str, selected_top: Dict, user_id: str, limit: int = 5) -> List[Dict]:
    """
    Search for bottom wear items (pants, jeans, skirts) that match a selected top.
    
    Use this tool after a top has been selected to find matching bottom wear.
    The search considers the color, style, and occasion of the selected top.
    
    Args:
        occasion (str): The occasion or event (e.g., "concert", "work", "party")
        selected_top (Dict): The previously selected top item with fields like color, style, category.
                           Should be a full item object with at least: item_id, color, style, category
        user_id (str): The unique identifier of the user
        limit (int, optional): Maximum number of items to return. Defaults to 5.
    
    Returns:
        List[Dict]: A list of bottom wear items that complement the selected top
    """
    top_color = selected_top.get('color', '')
    top_style = selected_top.get('style', '')
    
    # Create query that considers the top's characteristics
    query = f"{occasion} bottom wear pants jeans skirt matching {top_color} {top_style}"
    
    items = await search_wardrobe_items(query, user_id, limit * 2, None)
    
    # Filter to bottom-like categories
    bottom_categories = ['Jeans', 'Pants', 'Trousers', 'Skirt', 'Shorts', 'Leggings']
    bottom_items = [item for item in items if any(cat.lower() in item.get('category', '').lower() for cat in bottom_categories)]
    
    return bottom_items[:limit]


class ChatbotProcessor:
    """Core chatbot processing logic"""
    
    def __init__(self):
        # Initialize Gemini 2.0 Flash LLM with function calling
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-2.0-flash-exp",
            google_api_key=settings.GEMINI_API_KEY,
            temperature=0.7
        )
        
        # Bind all tools to the LLM
        self.llm_with_tools = self.llm.bind_tools([
            wardrobe_search_tool,
            search_top_wear,
            search_bottom_wear,
            store_selected_item
        ])
        
        # Build the graph
        self.graph = self._build_graph()
        logger.info("Chatbot processor initialized")
    
    def _build_graph(self) -> StateGraph:
        """Build the simplified LangGraph state machine"""
        workflow = StateGraph(ChatState)
        
        # Add single node for processing
        workflow.add_node("process_query", self._process_query)
        
        # Set entry point
        workflow.set_entry_point("process_query")
        
        # Add edge to end
        workflow.add_edge("process_query", END)
        
        return workflow.compile()
    
    async def _process_query(self, state: ChatState) -> ChatState:
        """Process user query with single system prompt and function calling"""
        try:
            # Get conversation history
            messages = state.get("messages", [])
            user_context = state.get("user_context", {})
            user_id = state.get("user_id")
            selected_items = state.get("selected_items", {})
            outfit_stage = state.get("outfit_stage")
            
            # Get system prompt
            system_prompt = get_fashion_assistant_system_prompt(user_context)
            
            # Create the conversation with system prompt
            conversation_messages = [
                SystemMessage(content=system_prompt),
                MessagesPlaceholder(variable_name="history"),
                HumanMessage(content=messages[-1].content if hasattr(messages[-1], 'content') else str(messages[-1]))
            ]
            
            # Get recent history (last 6 messages for better context)
            recent_history = messages[-7:-1] if len(messages) > 1 else []
            
            # Create prompt
            prompt = ChatPromptTemplate.from_messages(conversation_messages)
            
            # Generate response with function calling
            chain = prompt | self.llm_with_tools
            response = await chain.ainvoke({"history": recent_history})
            
            # Track selected items and outfit stage
            current_selected_items = selected_items.copy() if selected_items else {}
            current_outfit_stage = outfit_stage
            wardrobe_items = []
            recent_search_results = []  # Store recent search results to find selected items
            
            # Log response for debugging
            user_message_content = messages[-1].content if hasattr(messages[-1], 'content') else str(messages[-1])
            logger.info(f"Processing user message: '{user_message_content[:100]}'")
            logger.info(f"Response has tool_calls: {hasattr(response, 'tool_calls') and bool(response.tool_calls)}")
            
            # Check if user chose wardrobe but LLM didn't call search_top_wear
            # Look for wardrobe-related keywords in user message
            wardrobe_keywords = ['from wardrobe', 'wardrobe', 'my wardrobe', 'from my wardrobe']
            user_wants_wardrobe = any(keyword in user_message_content.lower() for keyword in wardrobe_keywords)
            
            # Check if LLM made tool calls
            has_tool_calls = hasattr(response, 'tool_calls') and response.tool_calls
            made_top_wear_call = False
            if has_tool_calls:
                made_top_wear_call = any(tc.get('name') == 'search_top_wear' for tc in response.tool_calls)
            
            # If user wants wardrobe but no tool call was made, log warning
            if user_wants_wardrobe and not made_top_wear_call:
                logger.warning(f"User chose wardrobe but LLM didn't call search_top_wear. Message: '{user_message_content}'")
                # Try to extract occasion from conversation history
                occasion = None
                occasion_keywords = ['concert', 'party', 'work', 'date', 'interview', 'wedding', 'formal', 'casual']
                for msg in messages[-5:]:  # Check last 5 messages
                    msg_content = msg.content if hasattr(msg, 'content') else str(msg)
                    for occ in occasion_keywords:
                        if occ in msg_content.lower():
                            occasion = occ
                            break
                    if occasion:
                        break
                
                if not occasion:
                    occasion = 'casual'  # Default
                
                logger.info(f"Attempting automatic search_top_wear for occasion: {occasion}")
                # Auto-trigger search if user clearly wants wardrobe
                try:
                    items = await search_top_wear.ainvoke({
                        'occasion': occasion,
                        'user_id': user_id,
                        'limit': 5
                    })
                    if items:
                        wardrobe_items.extend(items)
                        recent_search_results = items
                        current_outfit_stage = "searching_tops"
                        logger.info(f"Auto-triggered search found {len(items)} items")
                except Exception as e:
                    logger.error(f"Error in auto-triggered search: {str(e)}")
            
            # Check if the LLM wants to call tools
            if has_tool_calls:
                for tool_call in response.tool_calls:
                    tool_name = tool_call['name']
                    args = tool_call['args']
                    
                    if tool_name == 'wardrobe_search_tool':
                        search_query = args.get('query', '')
                        limit = args.get('limit', 10)
                        category = args.get('category')
                        
                        items = await wardrobe_search_tool.ainvoke({
                            'query': search_query,
                            'user_id': user_id,
                            'limit': limit,
                            'category': category
                        })
                        wardrobe_items.extend(items)
                        recent_search_results = items  # Store for item selection
                        logger.info(f"Wardrobe search executed: '{search_query}' found {len(items)} items")
                    
                    elif tool_name == 'search_top_wear':
                        occasion = args.get('occasion', '')
                        limit = args.get('limit', 5)
                        
                        items = await search_top_wear.ainvoke({
                            'occasion': occasion,
                            'user_id': user_id,
                            'limit': limit
                        })
                        
                        if not items:
                            logger.warning(f"No top wear items found for occasion: {occasion}")
                            # Don't set outfit_stage if no items found - let LLM handle it
                        else:
                            wardrobe_items.extend(items)
                            recent_search_results = items  # Store for item selection
                            current_outfit_stage = "searching_tops"
                            logger.info(f"Top wear search executed for '{occasion}': found {len(items)} items")
                            logger.info(f"Sample items: {[(item.get('item_id'), item.get('category'), item.get('color')) for item in items[:3]]}")
                    
                    elif tool_name == 'search_bottom_wear':
                        occasion = args.get('occasion', '')
                        selected_top = args.get('selected_top', {})
                        limit = args.get('limit', 5)
                        
                        # Use stored top if available and selected_top is incomplete
                        if current_selected_items.get('top') and (not selected_top or not selected_top.get('color')):
                            selected_top = current_selected_items['top']
                        
                        items = await search_bottom_wear.ainvoke({
                            'occasion': occasion,
                            'selected_top': selected_top,
                            'user_id': user_id,
                            'limit': limit
                        })
                        wardrobe_items.extend(items)
                        recent_search_results = items  # Store for item selection
                        current_outfit_stage = "searching_bottoms"
                        logger.info(f"Bottom wear search executed: found {len(items)} items")
                    
                    elif tool_name == 'store_selected_item':
                        item_id = args.get('item_id')
                        item_category = args.get('item_category')
                        
                        # Find the full item details from recent search results
                        full_item = None
                        for item in recent_search_results:
                            if item.get('item_id') == item_id:
                                full_item = item
                                break
                        
                        # If not found in recent results, create minimal item
                        if not full_item:
                            full_item = {'item_id': item_id, 'category': item_category}
                        
                        result = await store_selected_item.ainvoke({
                            'item_id': item_id,
                            'item_category': item_category,
                            'user_id': user_id
                        })
                        
                        # Store the full selected item based on category
                        if any(cat.lower() in item_category.lower() for cat in ['T-Shirt', 'Shirt', 'Blouse', 'Top', 'Sweater', 'Hoodie']):
                            current_selected_items['top'] = full_item
                            current_outfit_stage = "tops_selected"
                        elif any(cat.lower() in item_category.lower() for cat in ['Jeans', 'Pants', 'Skirt', 'Shorts', 'Trousers', 'Leggings']):
                            current_selected_items['bottom'] = full_item
                            current_outfit_stage = "complete"
                        
                        logger.info(f"Stored selected item: {item_category} ({item_id})")
            
            # Generate final response
            if wardrobe_items and len(wardrobe_items) > 0:
                # Log what items were found for debugging
                logger.info(f"Wardrobe items found: {len(wardrobe_items)} items")
                for idx, item in enumerate(wardrobe_items[:5]):
                    logger.info(f"Item {idx+1}: item_id={item.get('item_id')}, category={item.get('category')}, color={item.get('color')}, style={item.get('style')}, description={item.get('description', 'N/A')[:50]}")
                
                # Validate items have required fields
                valid_items = []
                for item in wardrobe_items:
                    if item.get('item_id') and item.get('category'):
                        valid_items.append(item)
                    else:
                        logger.warning(f"Skipping invalid item: {item}")
                
                if not valid_items:
                    logger.error("No valid wardrobe items found after validation")
                    state["final_response"] = "I couldn't find any matching items in your wardrobe. Please make sure you have uploaded items to your wardrobe first."
                    state["wardrobe_items"] = []
                    return state
                
                # Create a follow-up message with wardrobe context using only valid items
                wardrobe_context = get_wardrobe_search_context_prompt(valid_items)
                
                # Include selected items context if any
                selected_context = ""
                if current_selected_items.get('top'):
                    top = current_selected_items['top']
                    selected_context = f"\n\n**Currently Selected:**\n- Top: {top.get('category')} - {top.get('color', 'N/A')} ({top.get('style', 'N/A')})"
                
                # Create a more explicit instruction for the LLM
                user_query = messages[-1].content if hasattr(messages[-1], 'content') else str(messages[-1])
                
                # Combine everything with very explicit instructions
                combined_content = f"""User query: {user_query}

{wardrobe_context}{selected_context}

IMPORTANT REMINDER: 
- You must ONLY present the items listed above
- Use their EXACT category, color, style, and description
- DO NOT invent any items or descriptions
- Present them in the same order as listed (Option 1, Option 2, etc.)"""
                
                # Generate response with wardrobe context
                final_prompt = ChatPromptTemplate.from_messages([
                    SystemMessage(content=system_prompt),
                    MessagesPlaceholder(variable_name="history"),
                    HumanMessage(content=combined_content)
                ])
                
                final_chain = final_prompt | self.llm
                final_response = await final_chain.ainvoke({"history": recent_history})
                state["final_response"] = final_response.content
                state["wardrobe_items"] = valid_items  # Store only valid items
            else:
                # If no items found, provide a helpful message
                logger.warning("No wardrobe items found in search results")
                state["final_response"] = response.content if response.content else "I couldn't find any matching items in your wardrobe for this occasion. Would you like me to suggest general styling tips instead, or would you like to search for something else?"
                state["wardrobe_items"] = []
            
            # Set state values (wardrobe_items already set above)
            state["selected_items"] = current_selected_items
            state["outfit_stage"] = current_outfit_stage
            logger.info("Query processed successfully")
            
        except Exception as e:
            logger.error(f"Error processing query: {str(e)}")
            state["final_response"] = "I apologize, but I'm having trouble processing your request. Could you try rephrasing your question?"
            state["wardrobe_items"] = []
        
        return state
    
    async def process_chat(
        self,
        message: str,
        user_id: str,
        user_context: Optional[Dict] = None,
        chat_history: Optional[List] = None
    ) -> Dict:
        """Main chat processing interface"""
        try:
            # Prepare initial state
            messages = []
            if chat_history:
                for msg in chat_history:
                    if msg.get("role") == "user":
                        messages.append(HumanMessage(content=msg["content"]))
                    else:
                        messages.append(AIMessage(content=msg["content"]))
            
            messages.append(HumanMessage(content=message))
            
            initial_state = ChatState(
                messages=messages,
                user_id=user_id,
                user_context=user_context or {},
                wardrobe_items=None,
                final_response=None,
                selected_items=None,
                outfit_stage=None
            )
            
            # Run the graph
            final_state = await self.graph.ainvoke(initial_state)
            
            return {
                "response": final_state.get("final_response"),
                "wardrobe_items": final_state.get("wardrobe_items", []),
                "selected_items": final_state.get("selected_items", {}),
                "outfit_stage": final_state.get("outfit_stage"),
                "intent": "llm_determined"  # Intent is now determined by LLM, not hardcoded
            }
            
        except Exception as e:
            logger.error(f"Error in chat processing: {str(e)}")
            return {
                "response": "I apologize, but I'm having trouble processing your request. Could you try rephrasing?",
                "wardrobe_items": [],
                "selected_items": {},
                "outfit_stage": None,
                "intent": None
            }


# Singleton instance
chatbot_processor = ChatbotProcessor()
