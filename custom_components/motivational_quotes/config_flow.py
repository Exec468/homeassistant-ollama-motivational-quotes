"""Configuration flow for Motivational Quotes integration."""
import logging
import voluptuous as vol
from typing import Any, Dict, Optional

from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.data_entry_flow import FlowResult
from homeassistant.exceptions import HomeAssistantError
from homeassistant.const import CONF_HOST, CONF_PORT
import homeassistant.helpers.config_validation as cv

from .const import (
    DOMAIN,
    DEFAULT_PORT,
    DEFAULT_MODELS,
    DEFAULT_CATEGORIES,
    DEFAULT_MODEL,
    DEFAULT_CATEGORY,
    DEFAULT_FORMATTING,
    DEFAULT_REFRESH_INTERVAL,
)
from .ollama_client import OllamaClient

_LOGGER = logging.getLogger(__name__)


class ConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Motivational Quotes."""

    VERSION = 1

    def __init__(self):
        """Initialize the config flow."""
        self._ollama_client: Optional[OllamaClient] = None
        self._available_models: list = []
        self._connection_data: Dict[str, Any] = {}

    async def async_step_user(
        self, user_input: Optional[Dict[str, Any]] = None
    ) -> FlowResult:
        """Handle the initial step - connection details only."""
        errors = {}

        if user_input is not None:
            try:
                # Test connection to Ollama server
                host = user_input[CONF_HOST]
                port = user_input[CONF_PORT]
                
                self._ollama_client = OllamaClient(host, port)
                
                if await self._ollama_client.test_connection():
                    # Connection successful, store connection data and proceed to model selection
                    self._connection_data = user_input.copy()
                    return await self.async_step_models()
                else:
                    errors["base"] = "cannot_connect"
            except Exception as e:
                _LOGGER.error("Error during configuration: %s", e)
                errors["base"] = "unknown"

        # Show the connection form
        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema({
                vol.Required(CONF_HOST, default="10.1.10.3"): str,
                vol.Required(CONF_PORT, default=DEFAULT_PORT): cv.port,
            }),
            errors=errors,
        )

    async def async_step_models(
        self, user_input: Optional[Dict[str, Any]] = None
    ) -> FlowResult:
        """Handle the model selection step."""
        errors = {}

        # Fetch available models if not already done
        if not self._available_models:
            try:
                self._available_models = await self._ollama_client.get_available_models()
                if not self._available_models:
                    _LOGGER.error("No models found on Ollama server")
                    errors["base"] = "no_models_available"
            except Exception as e:
                _LOGGER.error("Error fetching available models: %s", e)
                errors["base"] = "cannot_fetch_models"

        # If we have errors, show the form with errors (can't proceed without models)
        if errors:
            return self.async_show_form(
                step_id="models",
                data_schema=vol.Schema({}),  # Empty schema since we can't show model selection
                errors=errors,
            )

        if user_input is not None:
            # Combine connection data with model selection and other settings
            final_data = {**self._connection_data, **user_input}
            
            return self.async_create_entry(
                title=f"Motivational Quotes - {self._connection_data[CONF_HOST]}",
                data=final_data,
            )

        # Show the model selection form
        return self.async_show_form(
            step_id="models",
            data_schema=vol.Schema({
                vol.Required("default_model", default=self._available_models[0]): vol.In(self._available_models),
                vol.Required("default_category", default=DEFAULT_CATEGORY): vol.In(DEFAULT_CATEGORIES),
                vol.Optional("default_prompt", default=""): str,
                vol.Optional("default_system_prompt", default=""): str,
                vol.Optional("default_context", default=""): str,
                vol.Optional("default_formatting", default=DEFAULT_FORMATTING): str,
                vol.Optional("refresh_interval", default=DEFAULT_REFRESH_INTERVAL): cv.positive_int,
            }),
            errors=errors,
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        """Get the options flow for this handler."""
        return OptionsFlow(config_entry)


class OptionsFlow(config_entries.OptionsFlow):
    """Handle options."""

    def __init__(self, config_entry):
        """Initialize options flow."""
        # config_entry is now automatically available as self.config_entry
        # No need to set it explicitly - this was deprecated in HA 2025.12
        self._available_models: list = []

    async def async_step_init(
        self, user_input: Optional[Dict[str, Any]] = None
    ) -> FlowResult:
        """Manage the options."""
        errors = {}
        
        # Fetch available models from the server
        if not self._available_models:
            try:
                host = self.config_entry.data.get(CONF_HOST)
                port = self.config_entry.data.get(CONF_PORT, DEFAULT_PORT)
                
                ollama_client = OllamaClient(host, port)
                
                if await ollama_client.test_connection():
                    self._available_models = await ollama_client.get_available_models()
                    if not self._available_models:
                        _LOGGER.error("No models found on Ollama server")
                        errors["base"] = "no_models_available"
                else:
                    _LOGGER.error("Cannot connect to Ollama server")
                    errors["base"] = "cannot_connect"
                    
                await ollama_client.close()
            except Exception as e:
                _LOGGER.error("Error fetching available models in options: %s", e)
                errors["base"] = "cannot_fetch_models"

        # If we have errors, show the form with errors (can't proceed without models)
        if errors:
            return self.async_show_form(
                step_id="init",
                data_schema=vol.Schema({}),  # Empty schema since we can't show model selection
                errors=errors,
            )
        
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)

        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema({
                vol.Optional(
                    "default_model",
                    default=self.config_entry.data.get("default_model", self._available_models[0])
                ): vol.In(self._available_models),
                vol.Optional(
                    "default_category",
                    default=self.config_entry.data.get("default_category", DEFAULT_CATEGORY)
                ): vol.In(DEFAULT_CATEGORIES),
                vol.Optional(
                    "default_prompt",
                    default=self.config_entry.data.get("default_prompt", "")
                ): str,
                vol.Optional(
                    "default_system_prompt",
                    default=self.config_entry.data.get("default_system_prompt", "")
                ): str,
                vol.Optional(
                    "default_context",
                    default=self.config_entry.data.get("default_context", "")
                ): str,
                vol.Optional(
                    "default_formatting",
                    default=self.config_entry.data.get("default_formatting", DEFAULT_FORMATTING)
                ): str,
                vol.Optional(
                    "refresh_interval",
                    default=self.config_entry.options.get("refresh_interval", 
                           self.config_entry.data.get("refresh_interval", DEFAULT_REFRESH_INTERVAL))
                ): cv.positive_int,
            }),
        )


class CannotConnect(HomeAssistantError):
    """Error to indicate we cannot connect."""
    pass


class InvalidHost(HomeAssistantError):
    """Error to indicate there is an invalid hostname."""
    pass
