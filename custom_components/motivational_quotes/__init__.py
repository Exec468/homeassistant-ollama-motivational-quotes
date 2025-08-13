"""The Motivational Quotes integration."""
import asyncio
import logging
from datetime import timedelta
from typing import Any, Dict, Optional

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_HOST, CONF_PORT
from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.exceptions import ConfigEntryNotReady
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.typing import ConfigType

from .const import (
    DOMAIN,
    DEFAULT_PORT,
    DEFAULT_REFRESH_INTERVAL,
    SERVICE_GENERATE_QUOTE,
    SERVICE_REFRESH_QUOTE,
)
from .ollama_client import OllamaClient

from .config_flow import ConfigFlow
from .sensor import MotivationalQuotesCoordinator

_LOGGER = logging.getLogger(__name__)

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)

PLATFORMS = ["sensor"]


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Set up the Motivational Quotes integration."""
    hass.data.setdefault(DOMAIN, {})
    
    # Config flow is automatically registered via the config_flow.py file
    # No need to manually register it here

    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up Motivational Quotes from a config entry."""
    hass.data.setdefault(DOMAIN, {})

    # Get configuration
    config = entry.data
    host = config[CONF_HOST]
    port = config.get(CONF_PORT, DEFAULT_PORT)
    refresh_interval = config.get("refresh_interval", DEFAULT_REFRESH_INTERVAL)

    _LOGGER.info("Setting up Motivational Quotes integration for %s:%s", host, port)

    try:
        # Test connection to Ollama server
        ollama_client = OllamaClient(host, port)
        if not await ollama_client.test_connection():
            raise ConfigEntryNotReady(f"Cannot connect to Ollama server at {host}:{port}")

        # Create Ollama client and coordinator
        ollama_client = OllamaClient(host, port)
        coordinator = MotivationalQuotesCoordinator(
            hass, ollama_client, config, refresh_interval, entry
        )

        # Store the ollama client and coordinator for later use
        hass.data[DOMAIN][entry.entry_id] = {
            "ollama_client": ollama_client,
            "coordinator": coordinator,
        }

        # Start the coordinator
        await coordinator.async_config_entry_first_refresh()

        # Set up platforms
        await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
        
        # Add options update listener
        entry.async_on_unload(entry.add_update_listener(async_update_options))

        # Set up frontend
        from .frontend import async_setup_frontend
        await async_setup_frontend(hass, entry)

        # Register services after coordinator is created
        async def async_generate_quote(call: ServiceCall) -> None:
            """Generate a new motivational quote."""
            try:
                entry_data = hass.data[DOMAIN].get(entry.entry_id)
                if not entry_data or "coordinator" not in entry_data:
                    _LOGGER.error("Coordinator not found")
                    return
                
                coordinator = entry_data["coordinator"]

                # Extract service parameters
                category = call.data.get("category")
                model = call.data.get("model")
                custom_prompt = call.data.get("custom_prompt")
                system_prompt = call.data.get("system_prompt")
                context = call.data.get("context")
                formatting = call.data.get("formatting")

                # Update config entry options with new values (if provided)
                new_options = {}
                if category is not None:
                    new_options["default_category"] = category
                if model is not None:
                    new_options["default_model"] = model
                if custom_prompt is not None:
                    new_options["default_prompt"] = custom_prompt
                if system_prompt is not None:
                    new_options["default_system_prompt"] = system_prompt
                if context is not None:
                    new_options["default_context"] = context
                if formatting is not None:
                    new_options["default_formatting"] = formatting

                # Update the config entry options if we have new values
                if new_options:
                    current_options = dict(entry.options)
                    current_options.update(new_options)
                    
                    _LOGGER.info("Updating config entry options: %s", new_options)
                    hass.config_entries.async_update_entry(entry, options=current_options)

                # Generate quote
                result = await coordinator.generate_quote_manual(
                    category=category,
                    model=model,
                    custom_prompt=custom_prompt,
                    system_prompt=system_prompt,
                )

                if result:
                    _LOGGER.info("Quote generated successfully via service call")
                else:
                    _LOGGER.error("Failed to generate quote via service call")

            except Exception as e:
                _LOGGER.error("Error in generate_quote service: %s", e)

        async def async_refresh_quote(call: ServiceCall) -> None:
            """Refresh the current motivational quote."""
            try:
                entry_data = hass.data[DOMAIN].get(entry.entry_id)
                if not entry_data or "coordinator" not in entry_data:
                    _LOGGER.error("Coordinator not found")
                    return
                
                coordinator = entry_data["coordinator"]

                # Request refresh
                await coordinator.async_request_refresh()
                _LOGGER.info("Quote refresh requested via service call")

            except Exception as e:
                _LOGGER.error("Error in refresh_quote service: %s", e)

        # Register the services
        hass.services.async_register(
            DOMAIN,
            SERVICE_GENERATE_QUOTE,
            async_generate_quote,
        )

        hass.services.async_register(
            DOMAIN,
            SERVICE_REFRESH_QUOTE,
            async_refresh_quote,
        )

        _LOGGER.info("Motivational Quotes integration setup completed successfully")
        return True

    except Exception as e:
        _LOGGER.error("Error setting up Motivational Quotes integration: %s", e)
        raise ConfigEntryNotReady(f"Error setting up integration: {e}") from e


async def async_update_options(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Update options."""
    _LOGGER.info("Options updated")
    
    # Update the coordinator's configuration without triggering a refresh
    # The service call that updated the options will handle generating a new quote if needed
    if entry.entry_id in hass.data[DOMAIN]:
        entry_data = hass.data[DOMAIN][entry.entry_id]
        if "coordinator" in entry_data:
            coordinator = entry_data["coordinator"]
            # Update refresh interval if it changed (without triggering refresh)
            new_refresh_interval = entry.options.get("refresh_interval")
            if new_refresh_interval and new_refresh_interval != coordinator.config.get("refresh_interval"):
                coordinator.update_interval = timedelta(seconds=new_refresh_interval)
                coordinator.config["refresh_interval"] = new_refresh_interval
                _LOGGER.info("Updated refresh interval to %s seconds", new_refresh_interval)


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)

    if unload_ok:
        # Unregister services
        hass.services.async_remove(DOMAIN, SERVICE_GENERATE_QUOTE)
        hass.services.async_remove(DOMAIN, SERVICE_REFRESH_QUOTE)
        
        # Clean up resources
        if entry.entry_id in hass.data[DOMAIN]:
            data = hass.data[DOMAIN][entry.entry_id]
            
            # Close Ollama client if it exists
            if "ollama_client" in data:
                await data["ollama_client"].close()
            
            # Remove from hass.data
            del hass.data[DOMAIN][entry.entry_id]

        _LOGGER.info("Motivational Quotes integration unloaded successfully")

    return unload_ok


async def async_reload_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Reload config entry."""
    await async_unload_entry(hass, entry)
    await async_setup_entry(hass, entry)
