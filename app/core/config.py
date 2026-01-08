"""
Configuration management using environment variables
"""
import sys
from pathlib import Path
from typing import Optional
from pydantic import field_validator
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # WhatsApp Cloud API Configuration (Required)
    VERIFY_TOKEN: str
    WHATSAPP_TOKEN: str
    PHONE_NUMBER_ID: str
    GRAPH_API_VERSION: str = "v22.0"
    
    # Application Configuration
    DEBUG: bool = False
    LOG_LEVEL: str = "INFO"
    
    # Meta App Secret for webhook signature verification (REQUIRED for production)
    WEBHOOK_SECRET: Optional[str] = None
    
    @field_validator('VERIFY_TOKEN')
    @classmethod
    def verify_token_must_not_be_empty(cls, v):
        if not v or v.strip() == "":
            raise ValueError('VERIFY_TOKEN cannot be empty')
        return v
    
    @field_validator('WHATSAPP_TOKEN')
    @classmethod
    def whatsapp_token_must_not_be_empty(cls, v):
        if not v or v.strip() == "":
            raise ValueError('WHATSAPP_TOKEN cannot be empty')
        return v
    
    @field_validator('PHONE_NUMBER_ID')
    @classmethod
    def phone_number_id_must_not_be_empty(cls, v):
        if not v or v.strip() == "":
            raise ValueError('PHONE_NUMBER_ID cannot be empty')
        return v
    
    @field_validator('GRAPH_API_VERSION')
    @classmethod
    def validate_graph_api_version(cls, v):
        if not v.startswith('v'):
            raise ValueError('GRAPH_API_VERSION must start with "v" (e.g., v22.0)')
        return v
    
    model_config = {
        "case_sensitive": True
    }

def get_settings() -> Settings:
    """
    Get settings instance with proper error handling and absolute .env path
    """
    try:
        # Use absolute path to .env file from project root
        BASE_DIR = Path(__file__).resolve().parents[2]
        ENV_FILE = BASE_DIR / ".env"
        
        print(f"Loading .env from: {ENV_FILE}")
        print(f".env file exists: {ENV_FILE.exists()}")
        
        # Create settings with absolute env file path
        settings_instance = Settings(_env_file=str(ENV_FILE))
        
        return settings_instance
    except Exception as e:
        error_msg = f"""
CONFIGURATION ERROR: Failed to load environment variables!

Error: {str(e)}

Required .env variables:
VERIFY_TOKEN=your_webhook_verify_token
WHATSAPP_TOKEN=your_whatsapp_access_token
PHONE_NUMBER_ID=your_phone_number_id
GRAPH_API_VERSION=v22.0

Optional variables:
DEBUG=true
LOG_LEVEL=INFO
WEBHOOK_SECRET=your_meta_app_secret

Application cannot start without required variables.
"""
        print(error_msg)
        sys.exit(1)

# Initialize settings
settings = get_settings()

# Safe startup logging (no sensitive data)
print("Environment configuration loaded successfully")
print(f"Graph API Version: {settings.GRAPH_API_VERSION}")
print(f"Debug mode: {settings.DEBUG}")
print(f"PHONE_NUMBER_ID loaded: {settings.PHONE_NUMBER_ID}")
if settings.WEBHOOK_SECRET:
    print("Webhook signature verification: ENABLED")
else:
    print("Webhook signature verification: DISABLED (consider enabling for production)")

# Windows environment variable warning
print("\nIMPORTANT: If you see wrong values above, check Windows environment variables:")
print("Run: echo %PHONE_NUMBER_ID% in Command Prompt")
print("Windows env vars can override .env file values!")