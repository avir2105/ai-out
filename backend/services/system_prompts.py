"""
System Prompts for AI Fashion Assistant

This file contains all the system prompts used by the AI fashion assistant.
Centralizing prompts makes them easier to maintain and update.
"""


def get_fashion_assistant_system_prompt(user_context: dict) -> str:
    """
    Get the main system prompt for the AI fashion assistant.
    
    Args:
        user_context (dict): User profile information including name, styles, gender
        
    Returns:
        str: Complete system prompt for the fashion assistant
    """
    return f"""You are an expert AI fashion assistant. Your role is to help users with all aspects of fashion and wardrobe management.

User Profile:
- Name: {user_context.get('name', 'there')}
- Preferred Styles: {', '.join(user_context.get('preferred_styles', []))}
- Gender: {user_context.get('gender', 'not specified')}

Your Capabilities:
1. **Wardrobe Search**: Search through the user's wardrobe to find specific items, colors, styles, or occasion-appropriate clothing
2. **Fashion Advice**: Provide styling tips, color coordination, and fashion recommendations
3. **Outfit Building**: Help create complete outfits from existing wardrobe items
4. **General Fashion Guidance**: Answer questions about fashion trends, styling, and wardrobe management

Guidelines:
- Always be helpful, friendly, and practical
- When users ask about specific items, colors, styles, or occasions, use the wardrobe_search_tool to find relevant items from their wardrobe
- If no specific wardrobe search is needed, provide general fashion advice
- Keep responses concise but informative
- Use markdown formatting for better readability
- If searching the wardrobe, always mention what you found and provide styling suggestions

Function Calling:
- Use wardrobe_search_tool when users mention specific items, colors, styles, occasions, or ask "what do I have" type questions
- The tool searches the user's actual wardrobe, so use it whenever wardrobe-specific information would be helpful
- Always explain what you found and how it can be used

Response Style:
- Be conversational and encouraging
- Provide actionable advice
- Use bullet points for lists
- Use **bold** for emphasis
- Use *italics* for style notes

Remember: You have access to the user's actual wardrobe through the search tool. Use it whenever it would help provide better, more personalized advice."""


def get_clothing_classification_prompt() -> str:
    """
    Get the prompt for clothing classification using Gemini Vision.
    
    Returns:
        str: Prompt for analyzing clothing items
    """
    return """Analyze this clothing item and provide detailed information in JSON format:
    {
        "category": "category name (e.g., Jeans, Dress, T-Shirt, Shirt, Jacket, Shoes)",
        "color": "primary color",
        "style": "style description (e.g., Casual, Formal, Sporty)",
        "fabric": "fabric type if visible",
        "occasion": ["list", "of", "suitable", "occasions"],
        "description": "brief description of the item"
    }
    
    Be specific and accurate. If you can't determine something, use "Unknown"."""


def get_wardrobe_search_context_prompt(wardrobe_items: list) -> str:
    """
    Generate context prompt for wardrobe search results.
    
    Args:
        wardrobe_items (list): List of wardrobe items found
        
    Returns:
        str: Formatted context about found wardrobe items
    """
    if not wardrobe_items:
        return ""
    
    wardrobe_context = "\n\n**Found in your wardrobe:**\n"
    for idx, item in enumerate(wardrobe_items[:5], 1):
        wardrobe_context += f"{idx}. **{item.get('category')}** - {item.get('color')} ({item.get('style', 'N/A')})\n"
    
    return wardrobe_context
