import json
import cv2
import numpy as np
from typing import Dict, Optional, List
from app.services.ollama_service import ollama_service
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)


class VisionAgent:
    def __init__(self):
        self.model = settings.VISION_MODEL

    @staticmethod
    def _normalize_model_name(name: str) -> str:
        return name if ":" in name else f"{name}:latest"

    async def is_vision_ready(self) -> bool:
        """Check whether current vision model is available and Ollama is online."""
        if not await ollama_service.is_available():
            return False

        models = await ollama_service.list_models()
        available = {
            self._normalize_model_name((m.get("name") or m.get("model") or "").strip())
            for m in models
            if (m.get("name") or m.get("model"))
        }
        return self._normalize_model_name(self.model.strip()) in available
    
    async def analyze_screenshot(self, image_path: str, context: Optional[str] = None) -> Dict:
        """Analyze a screenshot with vision model"""
        try:
            if not await self.is_vision_ready():
                return {
                    "mode": "text-only",
                    "vision_enabled": False,
                    "reason": f"Vision model '{self.model}' unavailable or Ollama offline",
                }

            prompt = self._build_analysis_prompt(context)
            
            response = await ollama_service.vision_analyze(
                image_path=image_path,
                prompt=prompt,
                model=self.model
            )
            
            if response:
                # Try to parse JSON response
                try:
                    result = json.loads(response)
                except json.JSONDecodeError:
                    result = {"raw_analysis": response}
                
                return result
            
            return {"error": "Vision analysis failed"}
        
        except Exception as e:
            logger.error(f"Vision agent error: {e}")
            return {"error": str(e)}
    
    async def extract_text(self, image_path: str) -> Dict:
        """Extract text from image using OCR"""
        try:
            if not await self.is_vision_ready():
                return {
                    "text": "",
                    "preprocessed": False,
                    "mode": "text-only",
                    "vision_enabled": False,
                }

            # Use OpenCV for basic text extraction
            image = cv2.imread(image_path)
            
            # Convert to grayscale
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            
            # Apply threshold
            _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
            
            # Use vision model for OCR
            prompt = "Extract all visible text from this image. Return the text in a structured format."
            
            response = await ollama_service.vision_analyze(
                image_path=image_path,
                prompt=prompt,
                model=self.model
            )
            
            return {
                "text": response or "",
                "preprocessed": True
            }
        
        except Exception as e:
            logger.error(f"Text extraction error: {e}")
            return {"error": str(e)}
    
    async def detect_ui_elements(self, image_path: str) -> Dict:
        """Detect UI elements like buttons, inputs, etc."""
        try:
            if not await self.is_vision_ready():
                return {
                    "mode": "text-only",
                    "vision_enabled": False,
                    "buttons": [],
                    "inputs": [],
                    "navigation": [],
                    "other": [],
                }

            prompt = """Analyze this UI screenshot and identify:
1. All clickable buttons (with their positions and labels)
2. Input fields (with their types and placeholders)
3. Navigation elements
4. Any important interactive elements

Return as JSON with structure:
{
  "buttons": [{"label": "...", "position": {"x": ..., "y": ...}, "type": "..."}],
  "inputs": [{"type": "...", "placeholder": "...", "position": {"x": ..., "y": ...}}],
  "navigation": [{"label": "...", "position": {"x": ..., "y": ...}}],
  "other": [{"description": "...", "position": {"x": ..., "y": ...}}]
}"""
            
            response = await ollama_service.vision_analyze(
                image_path=image_path,
                prompt=prompt,
                model=self.model
            )
            
            if response:
                try:
                    return json.loads(response)
                except json.JSONDecodeError:
                    return {"raw_response": response}
            
            return {"error": "UI detection failed"}
        
        except Exception as e:
            logger.error(f"UI detection error: {e}")
            return {"error": str(e)}
    
    async def understand_layout(self, image_path: str) -> Dict:
        """Understand the page layout structure"""
        try:
            if not await self.is_vision_ready():
                return {
                    "mode": "text-only",
                    "vision_enabled": False,
                    "sections": [],
                    "hierarchy": [],
                    "components": [],
                }

            prompt = """Analyze this webpage layout and describe:
1. Main sections (header, sidebar, content, footer)
2. Content hierarchy
3. Visual organization
4. Key components

Return as JSON with structure:
{
  "sections": [{"name": "...", "position": {"x": ..., "y": ..., "width": ..., "height": ...}}],
  "hierarchy": ["...", "..."],
  "components": [{"type": "...", "description": "..."}]
}"""
            
            response = await ollama_service.vision_analyze(
                image_path=image_path,
                prompt=prompt,
                model=self.model
            )
            
            if response:
                try:
                    return json.loads(response)
                except json.JSONDecodeError:
                    return {"raw_response": response}
            
            return {"error": "Layout understanding failed"}
        
        except Exception as e:
            logger.error(f"Layout understanding error: {e}")
            return {"error": str(e)}
    
    async def summarize_visual(self, image_path: str) -> str:
        """Generate a natural language summary of the visual content"""
        try:
            if not await self.is_vision_ready():
                return "Vision model tidak tersedia. Berjalan dalam mode text-only."

            prompt = "Provide a concise summary of what is shown in this image. Describe the main content, any text visible, and the overall purpose."
            
            response = await ollama_service.vision_analyze(
                image_path=image_path,
                prompt=prompt,
                model=self.model
            )
            
            return response or "Unable to generate summary"
        
        except Exception as e:
            logger.error(f"Visual summary error: {e}")
            return f"Error: {str(e)}"
    
    def _build_analysis_prompt(self, context: Optional[str] = None) -> str:
        """Build analysis prompt with context"""
        base_prompt = """Analyze this screenshot and provide:
1. A detailed description of what's visible
2. All text content (OCR)
3. UI elements and their purposes
4. Any interactive elements
5. The overall context and purpose of the page

Return as JSON with structure:
{
  "description": "...",
  "text_content": ["...", "..."],
  "ui_elements": [{"type": "...", "label": "...", "position": {"x": ..., "y": ...}}],
  "interactive_elements": [{"type": "...", "action": "..."}],
  "context": "...",
  "suggested_actions": ["...", "..."]
}"""
        
        if context:
            base_prompt = f"Context: {context}\n\n{base_prompt}"
        
        return base_prompt
    
    async def switch_model(self, model_name: str) -> bool:
        """Switch to a different vision model"""
        try:
            # Verify model is available
            models = await ollama_service.list_models()
            model_names = {
                self._normalize_model_name((m.get("name") or m.get("model") or "").strip())
                for m in models
                if (m.get("name") or m.get("model"))
            }
            
            if self._normalize_model_name(model_name) in model_names:
                self.model = model_name
                logger.info(f"Switched to vision model: {model_name}")
                return True
            
            return False
        
        except Exception as e:
            logger.error(f"Model switch failed: {e}")
            return False


# Global vision agent instance
vision_agent = VisionAgent()
