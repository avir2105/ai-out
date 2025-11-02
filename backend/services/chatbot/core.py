"""
Chatbot Core

Main ChatbotProcessor class that orchestrates all chatbot functionality.
"""

import logging
from langchain_google_genai import ChatGoogleGenerativeAI
from typing import Optional, Dict, List
from config import settings
from services.chatbot.tools import ALL_TOOLS
from services.chatbot.graph import build_chat_graph
from services.chatbot.state_preparer import prepare_chat_state

logger = logging.getLogger(__name__)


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
        self.llm_with_tools = self.llm.bind_tools(ALL_TOOLS)
        
        # Build the graph
        self.graph = build_chat_graph(self.llm_with_tools, self.llm)
        logger.info("Chatbot processor initialized")
    
    async def process_chat(
        self,
        message: str,
        user_id: str,
        user_context: Optional[Dict] = None,
        chat_history: Optional[List] = None
    ) -> Dict:
        """
        Main chat processing interface
        
        Args:
            message: User's message
            user_id: User identifier
            user_context: User profile information
            chat_history: Previous conversation messages
            
        Returns:
            Dictionary with response and metadata
        """
        try:
            # Prepare initial state
            initial_state = prepare_chat_state(message, user_id, user_context, chat_history)
            
            # Run the graph
            final_state = await self.graph.ainvoke(initial_state)
            
            return {
                "response": final_state.get("final_response"),
                "wardrobe_items": final_state.get("wardrobe_items", []),
                "selected_items": final_state.get("selected_items", {}),
                "outfit_stage": final_state.get("outfit_stage"),
                "intent": "llm_determined"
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

