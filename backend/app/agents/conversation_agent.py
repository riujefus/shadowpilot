from typing import Dict, Optional, List
from app.services.ollama_service import ollama_service
from app.core.config import settings
import json
import logging

logger = logging.getLogger(__name__)


class ConversationAgent:
    def __init__(self):
        self.model = settings.REASONING_MODEL
        self.tones = {
            "friendly": "Be warm, approachable, and use casual language",
            "funny": "Use humor, wit, and light-hearted language",
            "casual": "Be relaxed and informal",
            "respectful": "Be polite, considerate, and professional",
            "flirty-light": "Be playful and lightly flirtatious without being inappropriate",
            "confident": "Be self-assured and direct"
        }
    
    async def generate_suggestions(self, context: str, message: str, 
                                  tone: str = "friendly") -> List[str]:
        """Generate 3 suggested replies"""
        try:
            tone_instruction = self.tones.get(tone, self.tones["friendly"])
            
            prompt = f"""You are a conversation assistant. Generate 3 different suggested replies to the given message.

Context: {context}
Message to reply to: {message}
Tone: {tone_instruction}

Return ONLY a JSON array with 3 strings:
["suggestion 1", "suggestion 2", "suggestion 3"]

Each suggestion should:
- Be appropriate for the given tone
- Be relevant to the context
- Be natural and conversational
- Be concise (under 100 characters each)"""
            
            response = await ollama_service.reasoning(
                prompt=prompt,
                model=self.model
            )
            
            if response:
                try:
                    suggestions = json.loads(response)
                    if isinstance(suggestions, list) and len(suggestions) >= 3:
                        return suggestions[:3]
                    elif isinstance(suggestions, list):
                        return suggestions
                except json.JSONDecodeError:
                    # Fallback: extract suggestions from text
                    return self._extract_suggestions_from_text(response)
            
            return self._get_default_suggestions(tone)
        
        except Exception as e:
            logger.error(f"Suggestion generation error: {e}")
            return self._get_default_suggestions(tone)
    
    async def generate_tone_variants(self, message: str, 
                                   tones: List[str] = None) -> Dict[str, str]:
        """Generate variants of a message in different tones"""
        if tones is None:
            tones = list(self.tones.keys())[:3]
        
        variants = {}
        
        for tone in tones:
            try:
                tone_instruction = self.tones.get(tone, self.tones["friendly"])
                
                prompt = f"""Rewrite the following message in the specified tone.

Original message: {message}
Tone: {tone_instruction}

Return ONLY the rewritten message, nothing else."""
                
                response = await ollama_service.reasoning(
                    prompt=prompt,
                    model=self.model
                )
                
                if response:
                    variants[tone] = response.strip()
                else:
                    variants[tone] = message
            
            except Exception as e:
                logger.error(f"Tone variant error for {tone}: {e}")
                variants[tone] = message
        
        return variants
    
    async def summarize_conversation(self, messages: List[Dict]) -> str:
        """Summarize a conversation"""
        try:
            conversation_text = "\n".join([
                f"{msg.get('role', 'user')}: {msg.get('content', '')}"
                for msg in messages
            ])
            
            prompt = f"""Summarize the following conversation in 2-3 sentences.

Conversation:
{conversation_text}

Return ONLY the summary, nothing else."""
            
            response = await ollama_service.reasoning(
                prompt=prompt,
                model=self.model
            )
            
            return response or "Unable to summarize conversation"
        
        except Exception as e:
            logger.error(f"Conversation summary error: {e}")
            return f"Error: {str(e)}"
    
    async def analyze_sentiment(self, text: str) -> Dict:
        """Analyze sentiment of text"""
        try:
            prompt = f"""Analyze the sentiment of the following text.

Text: {text}

Return JSON with structure:
{{
  "sentiment": "positive|negative|neutral",
  "confidence": 0.0-1.0,
  "emotions": ["emotion1", "emotion2"],
  "explanation": "brief explanation"
}}"""
            
            response = await ollama_service.reasoning(
                prompt=prompt,
                model=self.model
            )
            
            if response:
                try:
                    return json.loads(response)
                except json.JSONDecodeError:
                    return {"raw_response": response}
            
            return {"error": "Sentiment analysis failed"}
        
        except Exception as e:
            logger.error(f"Sentiment analysis error: {e}")
            return {"error": str(e)}
    
    async def detect_intent(self, text: str) -> Dict:
        """Detect user intent from text"""
        try:
            prompt = f"""Detect the intent of the following text.

Text: {text}

Return JSON with structure:
{{
  "intent": "primary intent",
  "confidence": 0.0-1.0,
  "entities": {{"entity_type": "value"}},
  "suggested_actions": ["action1", "action2"]
}}"""
            
            response = await ollama_service.reasoning(
                prompt=prompt,
                model=self.model
            )
            
            if response:
                try:
                    return json.loads(response)
                except json.JSONDecodeError:
                    return {"raw_response": response}
            
            return {"error": "Intent detection failed"}
        
        except Exception as e:
            logger.error(f"Intent detection error: {e}")
            return {"error": str(e)}
    
    def _extract_suggestions_from_text(self, text: str) -> List[str]:
        """Extract suggestions from unstructured text"""
        # Simple fallback: split by common delimiters
        suggestions = []
        
        for delimiter in ["\n", ";", "|"]:
            if delimiter in text:
                suggestions = [s.strip() for s in text.split(delimiter) if s.strip()]
                break
        
        if not suggestions:
            suggestions = [text]
        
        return suggestions[:3]
    
    def _get_default_suggestions(self, tone: str) -> List[str]:
        """Get default suggestions based on tone"""
        defaults = {
            "friendly": ["That's interesting!", "Tell me more", "I agree with you"],
            "funny": ["Haha, nice one!", "You're hilarious", "That's a good joke"],
            "casual": ["Cool", "Yeah, for sure", "Sounds good"],
            "respectful": ["Thank you for sharing", "I appreciate that", "That's very kind"],
            "flirty-light": ["You're sweet", "That's charming", "I like that"],
            "confident": ["Absolutely", "No doubt about it", "I'm with you"]
        }
        
        return defaults.get(tone, defaults["friendly"])


# Global conversation agent instance
conversation_agent = ConversationAgent()
