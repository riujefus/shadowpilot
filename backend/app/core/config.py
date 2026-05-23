from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # API Settings
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    
    # Database
    DATABASE_URL: str = "sqlite+aiosqlite:///./database/shadowpilot.db"
    
    # Ollama Settings
    OLLAMA_HOST: str = "http://localhost:11434"
    
    # Vision Models
    VISION_MODEL: str = "qwen2.5-vl"
    VISION_MODEL_ALTERNATIVE: str = "gemma-vision"
    
    # Reasoning Models
    REASONING_MODEL: str = "qwen3"
    REASONING_MODEL_ALTERNATIVE: str = "llama3"
    
    # Browser Settings
    BROWSER_ENGINE: str = "chromium"
    BROWSER_HEADLESS: bool = False
    BROWSER_TIMEOUT: int = 30000
    SCREENSHOT_INTERVAL: int = 5000
    BROWSER_PERSISTENT_CONTEXT: bool = True
    BROWSER_PROFILE_DIR: str = "./browser_profiles"
    BROWSER_CHROME_CHANNEL: str = "chrome"
    BROWSER_LOCALE: str = "id-ID"
    BROWSER_TIMEZONE_ID: str = "Asia/Makassar"
    SOCIAL_SAFE_MODE: bool = True
    SOCIAL_ACTION_DELAY_MS: int = 900
    
    # AI Settings
    AI_TEMPERATURE: float = 0.7
    AI_MAX_TOKENS: int = 2048
    
    # Worker Settings
    MAX_WORKERS: int = 5
    
    # Storage Paths
    SCREENSHOTS_DIR: str = "./screenshots"
    LOGS_DIR: str = "./logs"
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
