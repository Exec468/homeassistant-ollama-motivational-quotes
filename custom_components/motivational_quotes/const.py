"""Constants for the Motivational Quotes integration."""
from typing import Final

# Domain
DOMAIN: Final = "motivational_quotes"

# Configuration keys
CONF_HOST: Final = "host"
CONF_PORT: Final = "port"
CONF_MODELS: Final = "models"
CONF_CATEGORIES: Final = "categories"
CONF_REFRESH_INTERVAL: Final = "refresh_interval"
CONF_DEFAULT_MODEL: Final = "default_model"
CONF_DEFAULT_CATEGORY: Final = "default_category"

# Default values
DEFAULT_PORT: Final = 11434
DEFAULT_REFRESH_INTERVAL: Final = 3600
DEFAULT_MODELS: Final = ["llama3.2", "qwen3:1.7b"]
DEFAULT_CATEGORIES: Final = [
    "Productivity & Focus",
    "Anti-Procrastination", 
    "Humorous Motivation",
    "Leadership & Growth",
    "Resilience & Persistence",
    "Creative Inspiration",
    "Custom Prompt"
]
DEFAULT_MODEL: Final = "llama3.2"
DEFAULT_CATEGORY: Final = "Productivity & Focus"
DEFAULT_FORMATTING: Final = "with clear, actionable language and positive energy. Maximum 30 words. "

# Category-specific contexts for quote generation
CATEGORY_CONTEXTS: Final = {
    "Productivity & Focus": "about productivity, focus, time management, and getting things done efficiently",
    "Anti-Procrastination": "about overcoming procrastination, taking immediate action, and breaking through mental barriers",
    "Humorous Motivation": "that is funny, witty, and motivational with humor while still being inspiring",
    "Leadership & Growth": "about leadership, personal development, growth mindset, and inspiring others",
    "Resilience & Persistence": "about resilience, persistence, overcoming obstacles, and never giving up",
    "Creative Inspiration": "about creativity, innovation, artistic expression, and thinking outside the box",
    "Custom Prompt": None  # Will use user's custom prompt instead
}

# Entity IDs
SENSOR_QUOTE: Final = "sensor.motivational_quote"
# SENSOR_QUOTE_RAW: Final = "sensor.motivational_quote_raw"  # ELIMINATED in Phase 1
SENSOR_QUOTE_DATA: Final = "sensor.motivational_quote_data"
SENSOR_QUOTE_STATUS: Final = "sensor.motivational_quote_status"



# Service names
SERVICE_GENERATE_QUOTE: Final = "generate_quote"
SERVICE_REFRESH_QUOTE: Final = "refresh_quote"

# State attributes
ATTR_QUOTE: Final = "quote"
ATTR_CATEGORY: Final = "category"
ATTR_MODEL: Final = "model"
ATTR_GENERATION_TIME: Final = "generation_time"
ATTR_TIMESTAMP: Final = "timestamp"
ATTR_CHAR_COUNT: Final = "char_count"
ATTR_WORD_COUNT: Final = "word_count"
ATTR_SOURCE: Final = "source"
ATTR_API_STATUS: Final = "api_status"
ATTR_RAW_RESPONSE: Final = "raw_response"
ATTR_SYSTEM_PROMPT: Final = "system_prompt"
ATTR_CONTEXT: Final = "context"

# Performance metrics attributes (decimal precision to 2 places)
ATTR_GENERATION_TIME_MS: Final = "generation_time_ms"
ATTR_TOTAL_PROCESSING_TIME_MS: Final = "total_processing_time_ms"

# System health attributes
ATTR_OLLAMA_HOST: Final = "ollama_host"
ATTR_CONSECUTIVE_FAILURES: Final = "consecutive_failures"
ATTR_UPTIME_PERCENTAGE: Final = "uptime_percentage"
ATTR_AVAILABLE_MODELS_COUNT: Final = "available_models_count"
ATTR_LAST_CONNECTION_CHECK: Final = "last_connection_check"

# Ollama API
OLLAMA_API_ENDPOINT: Final = "/api/generate"
OLLAMA_TIMEOUT: Final = 30
