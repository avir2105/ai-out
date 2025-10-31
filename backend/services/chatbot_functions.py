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


# Define the wardrobe search tool for LangGraph
@tool
async def wardrobe_search_tool(query: str, user_id: str, limit: int = 10) -> List[Dict]:
    """
    Search for wardrobe items based on user query and preferences.
    
    This function searches through the user's wardrobe to find items that match
    the given query. It can be used to find specific clothing items, colors,
    styles, or items suitable for particular occasions.
    
    Args:
        query (str): The search query describing what the user is looking for.
                    Examples: "blue jeans", "formal shirt", "casual wear", 
                    "party dress", "winter jacket", "black shoes"
        user_id (str): The unique identifier of the user whose wardrobe to search
        limit (int, optional): Maximum number of items to return. Defaults to 10.
    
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
    return await search_wardrobe_items(query, user_id, limit)


class ChatbotProcessor:
    """Core chatbot processing logic"""
    
    def __init__(self):
        # Initialize Gemini 2.0 Flash LLM with function calling
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-2.0-flash-exp",
            google_api_key=settings.GEMINI_API_KEY,
            temperature=0.7
        )
        
        # Bind the tool to the LLM
        self.llm_with_tools = self.llm.bind_tools([wardrobe_search_tool])
        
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
            
            # Get system prompt
            system_prompt = get_fashion_assistant_system_prompt(user_context)
            
            # Create the conversation with system prompt
            conversation_messages = [
                SystemMessage(content=system_prompt),
                MessagesPlaceholder(variable_name="history"),
                HumanMessage(content=messages[-1].content if hasattr(messages[-1], 'content') else str(messages[-1]))
            ]
            
            # Get recent history (last 3 messages)
            recent_history = messages[-4:-1] if len(messages) > 1 else []
            
            # Create prompt
            prompt = ChatPromptTemplate.from_messages(conversation_messages)
            
            # Generate response with function calling
            chain = prompt | self.llm_with_tools
            response = await chain.ainvoke({"history": recent_history})
            
            # Check if the LLM wants to call the wardrobe search tool
            wardrobe_items = []
            if hasattr(response, 'tool_calls') and response.tool_calls:
                for tool_call in response.tool_calls:
                    if tool_call['name'] == 'wardrobe_search_tool':
                        # Extract arguments
                        args = tool_call['args']
                        search_query = args.get('query', '')
                        limit = args.get('limit', 10)
                        
                        # Call the tool
                        items = await wardrobe_search_tool.ainvoke({
                            'query': search_query,
                            'user_id': user_id,
                            'limit': limit
                        })
                        wardrobe_items.extend(items)
                        
                        logger.info(f"Wardrobe search executed: '{search_query}' found {len(items)} items")
            
            # Generate final response
            if wardrobe_items:
                # Create a follow-up message with wardrobe context
                wardrobe_context = get_wardrobe_search_context_prompt(wardrobe_items)
                
                # Generate response with wardrobe context
                final_prompt = ChatPromptTemplate.from_messages([
                    SystemMessage(content=system_prompt),
                    MessagesPlaceholder(variable_name="history"),
                    HumanMessage(content=f"{messages[-1].content if hasattr(messages[-1], 'content') else str(messages[-1])}\n{wardrobe_context}")
                ])
                
                final_chain = final_prompt | self.llm
                final_response = await final_chain.ainvoke({"history": recent_history})
                state["final_response"] = final_response.content
            else:
                state["final_response"] = response.content
            
            state["wardrobe_items"] = wardrobe_items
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
                final_response=None
            )
            
            # Run the graph
            final_state = await self.graph.ainvoke(initial_state)
            
            return {
                "response": final_state.get("final_response"),
                "wardrobe_items": final_state.get("wardrobe_items", []),
                "intent": "llm_determined"  # Intent is now determined by LLM, not hardcoded
            }
            
        except Exception as e:
            logger.error(f"Error in chat processing: {str(e)}")
            return {
                "response": "I apologize, but I'm having trouble processing your request. Could you try rephrasing?",
                "wardrobe_items": [],
                "intent": None
            }


# Singleton instance
chatbot_processor = ChatbotProcessor()
