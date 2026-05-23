from fastapi import APIRouter, HTTPException
from app.services.ollama_service import ollama_service
from app.core.config import settings
from pydantic import BaseModel, ConfigDict
from typing import Optional, List, Dict
from pathlib import Path
import os
import fnmatch

router = APIRouter(prefix="/models", tags=["models"])


class PullModelRequest(BaseModel):
    model_config = ConfigDict(protected_namespaces=())

    model_name: str


class SwitchModelRequest(BaseModel):
    model_config = ConfigDict(protected_namespaces=())

    model_type: str  # vision or reasoning
    model_name: str


ONLINE_MODEL_CATALOG: List[Dict] = [
    {"name": "qwen2.5-vl:latest", "type": "remote", "family": "vision", "provider": "ollama-registry"},
    {"name": "gemma3:latest", "type": "remote", "family": "vision", "provider": "ollama-registry"},
    {"name": "qwen3:latest", "type": "remote", "family": "reasoning", "provider": "ollama-registry"},
    {"name": "llama3.2:latest", "type": "remote", "family": "reasoning", "provider": "ollama-registry"},
    {"name": "deepseek-r1:latest", "type": "remote", "family": "reasoning", "provider": "ollama-registry"},
    {"name": "flux.1-dev.safetensors", "type": "remote", "family": "image", "provider": "local-file-source"},
    {"name": "sdxl_base_1.0.safetensors", "type": "remote", "family": "image", "provider": "local-file-source"},
]


def _normalize_ollama_name(name: str) -> str:
    return name if ":" in name else f"{name}:latest"


def _collect_ollama_offline_models(ollama_models: List[Dict]) -> List[Dict]:
    normalized = []
    for model in ollama_models:
        name = model.get("name") or model.get("model")
        if not name:
            continue
        normalized.append({
            "name": _normalize_ollama_name(name),
            "type": "ollama",
            "family": "reasoning",
            "location": model.get("source") or "ollama",
            "size": model.get("size"),
        })
    return normalized


def _candidate_local_model_roots() -> List[Path]:
    home = Path.home()
    roots = [
        home / "ComfyUI" / "models",
        home / "stable-diffusion-webui" / "models",
        home / "AppData" / "Roaming" / "StabilityMatrix" / "Models",
        Path("D:/models"),
        Path("D:/AI/models"),
    ]

    extra_roots = os.getenv("SHADOWPILOT_MODEL_PATHS", "")
    for raw in extra_roots.split(";"):
        raw = raw.strip()
        if raw:
            roots.append(Path(raw))

    # Keep existing only and deduplicate.
    unique_roots: List[Path] = []
    seen = set()
    for root in roots:
        key = str(root).lower()
        if key not in seen and root.exists():
            seen.add(key)
            unique_roots.append(root)
    return unique_roots


def _detect_family_from_filename(name: str) -> str:
    lowered = name.lower()
    if "flux" in lowered or "sd" in lowered or "stable-diffusion" in lowered:
        return "image"
    return "unknown"


def _collect_local_file_models() -> List[Dict]:
    patterns = ["*.safetensors", "*.ckpt", "*.gguf"]
    found: List[Dict] = []
    seen = set()

    for root in _candidate_local_model_roots():
        try:
            for file_path in root.rglob("*"):
                if not file_path.is_file():
                    continue
                matches = any(fnmatch.fnmatch(file_path.name.lower(), p.replace("*", "*")) for p in patterns)
                if not matches:
                    continue
                file_name = file_path.name
                family = _detect_family_from_filename(file_name)
                key = str(file_path).lower()
                if key in seen:
                    continue
                seen.add(key)
                found.append({
                    "name": file_name,
                    "type": "file",
                    "family": family,
                    "location": str(file_path),
                    "size": file_path.stat().st_size,
                })
        except Exception:
            continue
    return found


@router.get("/")
async def list_models():
    """List all available models"""
    models = await ollama_service.list_models()
    return {"models": models}


@router.get("/discovery")
async def discover_models():
    """Discover offline and online model choices."""
    ollama_models = await ollama_service.list_models()
    offline_models = _collect_ollama_offline_models(ollama_models)
    offline_models.extend(_collect_local_file_models())

    # De-duplicate by (name, location).
    unique = []
    seen = set()
    for model in offline_models:
        key = (model.get("name"), model.get("location"))
        if key in seen:
            continue
        seen.add(key)
        unique.append(model)

    return {
        "offline": unique,
        "online": ONLINE_MODEL_CATALOG,
        "ollama_api_online": len(ollama_models) > 0,
    }


@router.post("/pull")
async def pull_model(request: PullModelRequest):
    """Pull/download a model"""
    success = await ollama_service.pull_model(request.model_name)
    
    if success:
        return {"status": "pulled", "model": request.model_name}
    
    raise HTTPException(status_code=500, detail="Failed to pull model")


@router.delete("/{model_name}")
async def delete_model(model_name: str):
    """Delete a model"""
    success = await ollama_service.delete_model(model_name)
    
    if success:
        return {"status": "deleted", "model": model_name}
    
    raise HTTPException(status_code=500, detail="Failed to delete model")


@router.get("/{model_name}")
async def get_model_info(model_name: str):
    """Get model information"""
    info = await ollama_service.get_model_info(model_name)
    
    if info:
        return info
    
    raise HTTPException(status_code=404, detail="Model not found")


@router.post("/switch")
async def switch_model(request: SwitchModelRequest):
    """Switch active model"""
    from app.agents.vision_agent import vision_agent
    from app.agents.browser_agent import browser_agent
    
    if request.model_type == "vision":
        success = await vision_agent.switch_model(request.model_name)
    elif request.model_type == "reasoning":
        models = await ollama_service.list_models()
        model_names = {
            _normalize_ollama_name((model.get("name") or model.get("model") or ""))
            for model in models
            if (model.get("name") or model.get("model"))
        }
        requested = _normalize_ollama_name(request.model_name)
        if requested in model_names:
            browser_agent.model = request.model_name
            success = True
        else:
            success = False
    else:
        raise HTTPException(status_code=400, detail="Invalid model type")
    
    if success:
        return {"status": "switched", "model_type": request.model_type, "model": request.model_name}
    
    raise HTTPException(status_code=500, detail="Failed to switch model")


@router.get("/active/current")
async def get_active_models():
    """Get currently active models"""
    from app.agents.vision_agent import vision_agent
    from app.agents.browser_agent import browser_agent
    
    return {
        "vision": vision_agent.model,
        "reasoning": browser_agent.model
    }
