import httpx
import json
import base64
from pathlib import Path
from typing import Dict, Optional, List
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)


class OllamaService:
    def __init__(self):
        self.base_url = settings.OLLAMA_HOST
        self.client = httpx.AsyncClient(timeout=60.0)
    
    async def close(self):
        await self.client.aclose()

    async def is_available(self) -> bool:
        """Check if Ollama API is reachable."""
        try:
            response = await self.client.get(f"{self.base_url}/api/tags")
            return response.status_code == 200
        except Exception:
            return False
    
    async def list_models(self) -> List[Dict]:
        """List available models"""
        try:
            response = await self.client.get(f"{self.base_url}/api/tags")
            if response.status_code == 200:
                data = response.json()
                models = data.get('models', [])
                if models:
                    return models
            return self._list_local_manifest_models()
        except Exception as e:
            logger.error(f"Failed to list models: {e}")
            return self._list_local_manifest_models()

    def _list_local_manifest_models(self) -> List[Dict]:
        """Read locally installed Ollama manifests when the Ollama API is down."""
        manifest_root = Path.home() / ".ollama" / "models" / "manifests"
        if not manifest_root.exists():
            return []

        models: List[Dict] = []
        for manifest in manifest_root.rglob("*"):
            if not manifest.is_file():
                continue

            try:
                relative = manifest.relative_to(manifest_root)
                parts = relative.parts
                if len(parts) < 4:
                    continue

                namespace = parts[-2]
                tag = parts[-1]
                name = f"{namespace}:{tag}"
                models.append({
                    "name": name,
                    "model": name,
                    "size": None,
                    "modified_at": None,
                    "source": "local-manifest",
                })
            except Exception as e:
                logger.debug(f"Failed to read Ollama manifest {manifest}: {e}")

        return sorted(models, key=lambda item: item["name"])
    
    async def pull_model(self, model_name: str) -> bool:
        """Pull/download a model"""
        try:
            response = await self.client.post(
                f"{self.base_url}/api/pull",
                json={"name": model_name},
                timeout=None
            )
            return response.status_code == 200
        except Exception as e:
            logger.error(f"Failed to pull model {model_name}: {e}")
            return False
    
    async def delete_model(self, model_name: str) -> bool:
        """Delete a model"""
        try:
            response = await self.client.delete(
                f"{self.base_url}/api/delete",
                json={"name": model_name}
            )
            return response.status_code == 200
        except Exception as e:
            logger.error(f"Failed to delete model {model_name}: {e}")
            return False
    
    async def generate(self, model: str, prompt: str, images: Optional[List[str]] = None, 
                       system: Optional[str] = None, temperature: float = 0.7,
                       max_tokens: int = 2048) -> Optional[Dict]:
        """Generate text with optional images (vision)"""
        try:
            payload = {
                "model": model,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": temperature,
                    "num_predict": max_tokens
                }
            }
            
            if system:
                payload["system"] = system
            
            if images:
                payload["images"] = images
            
            response = await self.client.post(
                f"{self.base_url}/api/generate",
                json=payload
            )
            
            if response.status_code == 200:
                return response.json()
            return None
        except Exception as e:
            logger.error(f"Generation failed: {e}")
            return None
    
    async def chat(self, model: str, messages: List[Dict], temperature: float = 0.7,
                   max_tokens: int = 2048) -> Optional[Dict]:
        """Chat completion"""
        try:
            payload = {
                "model": model,
                "messages": messages,
                "stream": False,
                "options": {
                    "temperature": temperature,
                    "num_predict": max_tokens
                }
            }
            
            response = await self.client.post(
                f"{self.base_url}/api/chat",
                json=payload
            )
            
            if response.status_code == 200:
                return response.json()
            return None
        except Exception as e:
            logger.error(f"Chat failed: {e}")
            return None
    
    async def embed(self, model: str, text: str) -> Optional[List[float]]:
        """Generate embeddings"""
        try:
            payload = {
                "model": model,
                "prompt": text
            }
            
            response = await self.client.post(
                f"{self.base_url}/api/embed",
                json=payload
            )
            
            if response.status_code == 200:
                data = response.json()
                return data.get('embedding')
            return None
        except Exception as e:
            logger.error(f"Embedding failed: {e}")
            return None
    
    async def encode_image(self, image_path: str) -> Optional[str]:
        """Encode image to base64"""
        try:
            with open(image_path, 'rb') as f:
                return base64.b64encode(f.read()).decode('utf-8')
        except Exception as e:
            logger.error(f"Failed to encode image: {e}")
            return None
    
    async def vision_analyze(self, image_path: str, prompt: str, 
                            model: Optional[str] = None) -> Optional[str]:
        """Analyze image with vision model"""
        if model is None:
            model = settings.VISION_MODEL
        
        try:
            image_base64 = await self.encode_image(image_path)
            if not image_base64:
                return None
            
            result = await self.generate(
                model=model,
                prompt=prompt,
                images=[image_base64],
                temperature=settings.AI_TEMPERATURE,
                max_tokens=settings.AI_MAX_TOKENS
            )
            
            if result:
                return result.get('response')
            return None
        except Exception as e:
            logger.error(f"Vision analysis failed: {e}")
            return None
    
    async def reasoning(self, prompt: str, model: Optional[str] = None,
                       system: Optional[str] = None) -> Optional[str]:
        """Reasoning with text model"""
        if model is None:
            model = settings.REASONING_MODEL
        
        try:
            result = await self.generate(
                model=model,
                prompt=prompt,
                system=system,
                temperature=settings.AI_TEMPERATURE,
                max_tokens=settings.AI_MAX_TOKENS
            )
            
            if result:
                return result.get('response')
            return None
        except Exception as e:
            logger.error(f"Reasoning failed: {e}")
            return None
    
    async def get_model_info(self, model_name: str) -> Optional[Dict]:
        """Get model information"""
        try:
            response = await self.client.post(
                f"{self.base_url}/api/show",
                json={"name": model_name}
            )
            
            if response.status_code == 200:
                return response.json()
            return None
        except Exception as e:
            logger.error(f"Failed to get model info: {e}")
            return None


# Global ollama service instance
ollama_service = OllamaService()
