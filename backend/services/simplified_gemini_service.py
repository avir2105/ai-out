"""
Simplified Gemini Service

This service only handles clothing classification for uploaded images.
All other functionality has been moved to the simplified chatbot.
"""

import google.generativeai as genai
from PIL import Image
import json
import logging
from typing import Dict
from config import settings
from services.system_prompts import get_clothing_classification_prompt

logger = logging.getLogger(__name__)

# Configure Gemini
genai.configure(api_key=settings.GEMINI_API_KEY)


class SimplifiedGeminiService:
    def __init__(self):
        # Use Gemini 2.0 Flash - supports both vision and text
        try:
            self.vision_model = genai.GenerativeModel('gemini-2.0-flash-exp')
            logger.info("Simplified Gemini service initialized with gemini-2.0-flash-exp")
        except Exception as e:
            logger.error(f"Failed to initialize Gemini models: {e}")
            raise
    
    async def classify_clothing(self, image_path: str) -> Dict:
        """
        Classify clothing item using Gemini Vision
        Returns: category, color, style, fabric, occasion
        """
        try:
            image = Image.open(image_path)
            
            prompt = get_clothing_classification_prompt()
            
            response = self.vision_model.generate_content([prompt, image])
            
            # Extract JSON from response
            result_text = response.text
            # Try to extract JSON from markdown code blocks if present
            if "```json" in result_text:
                result_text = result_text.split("```json")[1].split("```")[0].strip()
            elif "```" in result_text:
                result_text = result_text.split("```")[1].split("```")[0].strip()
            
            result = json.loads(result_text)
            logger.info(f"Clothing classified: {result.get('category')}")
            return result
            
        except Exception as e:
            logger.error(f"Error classifying clothing: {str(e)}")
            # Return default classification
            return {
                "category": "Unknown",
                "color": "Unknown",
                "style": "Unknown",
                "fabric": "Unknown",
                "occasion": ["Casual"],
                "description": "Unable to analyze image"
            }


# Singleton instance
simplified_gemini_service = SimplifiedGeminiService()
