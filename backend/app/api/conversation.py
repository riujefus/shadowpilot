from fastapi import APIRouter, HTTPException
from app.agents.conversation_agent import conversation_agent
from app.services.ollama_service import ollama_service
from pydantic import BaseModel
from typing import List, Optional

router = APIRouter(prefix="/conversation", tags=["conversation"])


class SuggestionRequest(BaseModel):
    context: str
    message: str
    tone: str = "friendly"


class ToneVariantRequest(BaseModel):
    message: str
    tones: Optional[List[str]] = None


class ConversationSummaryRequest(BaseModel):
    messages: List[dict]


@router.post("/suggestions")
async def get_suggestions(request: SuggestionRequest):
    """Generate reply suggestions"""
    if not await ollama_service.is_available():
        raise HTTPException(status_code=503, detail="Ollama offline. Jalankan `ollama serve` terlebih dahulu.")
    suggestions = await conversation_agent.generate_suggestions(
        request.context,
        request.message,
        request.tone
    )
    return {"suggestions": suggestions}


@router.post("/tone-variants")
async def get_tone_variants(request: ToneVariantRequest):
    """Generate tone variants"""
    if not await ollama_service.is_available():
        raise HTTPException(status_code=503, detail="Ollama offline. Jalankan `ollama serve` terlebih dahulu.")
    variants = await conversation_agent.generate_tone_variants(
        request.message,
        request.tones
    )
    return variants


@router.post("/summarize")
async def summarize_conversation(request: ConversationSummaryRequest):
    """Summarize a conversation"""
    if not await ollama_service.is_available():
        raise HTTPException(status_code=503, detail="Ollama offline. Jalankan `ollama serve` terlebih dahulu.")
    summary = await conversation_agent.summarize_conversation(request.messages)
    return {"summary": summary}


@router.post("/sentiment")
async def analyze_sentiment(text: str):
    """Analyze sentiment of text"""
    if not await ollama_service.is_available():
        raise HTTPException(status_code=503, detail="Ollama offline. Jalankan `ollama serve` terlebih dahulu.")
    sentiment = await conversation_agent.analyze_sentiment(text)
    return sentiment


@router.post("/intent")
async def detect_intent(text: str):
    """Detect intent from text"""
    if not await ollama_service.is_available():
        raise HTTPException(status_code=503, detail="Ollama offline. Jalankan `ollama serve` terlebih dahulu.")
    intent = await conversation_agent.detect_intent(text)
    return intent
