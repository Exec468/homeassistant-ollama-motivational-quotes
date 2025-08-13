"""Frontend registration for Motivational Quotes."""

from __future__ import annotations

import os
from homeassistant.core import HomeAssistant
from homeassistant.config_entries import ConfigEntry
from homeassistant.components.http import StaticPathConfig
from homeassistant.components.frontend import add_extra_js_url

DOMAIN = "motivational_quotes"

async def async_setup_frontend(hass: HomeAssistant, config_entry: ConfigEntry) -> None:
    """Set up the frontend."""
    # Get the integration directory
    integration_dir = os.path.dirname(__file__)
    frontend_dir = os.path.join(integration_dir, "frontend")
    
    # Register static path
    await hass.http.async_register_static_paths([
        StaticPathConfig(
            url_path=f"/{DOMAIN}/frontend",
            path=frontend_dir,
            cache_headers=False
        )
    ])
    
    # Auto-register the card
    #add_extra_js_url(hass, f"/{DOMAIN}/frontend/motivational-quote-card.js")
