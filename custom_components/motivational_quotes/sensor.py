"""Sensor platform for Motivational Quotes integration."""
import asyncio
import logging
import time
from datetime import datetime, timedelta
from typing import Any, Dict, Optional

from homeassistant.components.sensor import SensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.typing import StateType
from homeassistant.helpers.update_coordinator import (
    CoordinatorEntity,
    DataUpdateCoordinator,
)
from homeassistant.const import (
    ATTR_ATTRIBUTION,
    CONF_NAME,
    CONF_UNIT_OF_MEASUREMENT,
    CONF_ICON,
)

from .const import (
    DOMAIN,
    ATTR_QUOTE,
    ATTR_CATEGORY,
    ATTR_MODEL,
    ATTR_GENERATION_TIME,
    ATTR_TIMESTAMP,
    ATTR_CHAR_COUNT,
    ATTR_WORD_COUNT,
    ATTR_SOURCE,
    ATTR_API_STATUS,
    ATTR_RAW_RESPONSE,
    ATTR_SYSTEM_PROMPT,
    ATTR_CONTEXT,
    ATTR_GENERATION_TIME_MS,
    ATTR_TOTAL_PROCESSING_TIME_MS,
    ATTR_OLLAMA_HOST,
    ATTR_CONSECUTIVE_FAILURES,
    ATTR_UPTIME_PERCENTAGE,
    ATTR_AVAILABLE_MODELS_COUNT,
    ATTR_LAST_CONNECTION_CHECK,
    DEFAULT_REFRESH_INTERVAL,
    DEFAULT_FORMATTING,
)
from .ollama_client import OllamaClient

_LOGGER = logging.getLogger(__name__)

SCAN_INTERVAL = timedelta(seconds=30)


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the Motivational Quotes sensor platform."""
    config = config_entry.data
    
    # Get the coordinator from hass.data (created in __init__.py)
    if DOMAIN not in hass.data or config_entry.entry_id not in hass.data[DOMAIN]:
        _LOGGER.error("Coordinator not found in hass.data")
        return
        
    entry_data = hass.data[DOMAIN][config_entry.entry_id]
    if "coordinator" not in entry_data:
        _LOGGER.error("Coordinator not found in entry data")
        return
        
    coordinator = entry_data["coordinator"]

    # Add entities with config_entry.entry_id for unique IDs
    # NOTE: Raw sensor eliminated as per Phase 1 redesign
    entities = [
        MotivationalQuoteSensor(coordinator, "Motivational Quote", config_entry.entry_id),
        MotivationalQuoteDataSensor(coordinator, "Motivational Quote Data", config_entry.entry_id),
        MotivationalQuoteStatusSensor(coordinator, "Motivational Quote Status", config_entry.entry_id),
    ]

    async_add_entities(entities)


class MotivationalQuotesCoordinator(DataUpdateCoordinator):
    """Coordinator for managing motivational quotes data."""

    def __init__(
        self,
        hass: HomeAssistant,
        ollama_client: OllamaClient,
        config: Dict[str, Any],
        refresh_interval: int,
        config_entry = None,
    ):
        """Initialize the coordinator."""
        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            update_interval=timedelta(seconds=refresh_interval),
        )
        self.ollama_client = ollama_client
        self.config = config
        self.config_entry = config_entry
        self._last_quote_data: Optional[Dict[str, Any]] = None
        self._failure_count = 0
        self._connection_checks = []  # Track connection check history for uptime calculation
        self._last_connection_check = None  # Track actual last connection check time
        self._cached_available_models = []  # Cache available models to avoid frequent API calls
        self._models_cache_time = 0  # Timestamp of last models fetch
        self._models_cache_duration = 300  # Cache models for 5 minutes

    async def _async_update_data(self) -> Optional[Dict[str, Any]]:
        """Update data from Ollama server."""
        # START: Total processing timing
        total_start = time.time()
        
        # Ensure models cache is populated (only fetches if cache is empty or expired)
        await self._get_available_models()
        
        try:
            # Get current configuration, prioritizing options over initial config
            current_config = self._get_current_config()
            
            category_value = current_config.get("default_category", "Productivity & Focus")
            model_value = current_config.get("default_model", "llama3.2")
            custom_prompt_value = current_config.get("default_prompt", None)
            system_prompt_value = current_config.get("default_system_prompt", None)
            context_value = current_config.get("default_context", None)
            formatting_value = current_config.get("default_formatting", DEFAULT_FORMATTING)

            # Generate quote
            _LOGGER.info("Generating quote with: model=%s, category=%s, custom_prompt=%s", 
                        model_value, category_value, custom_prompt_value)
            
            quote_data = await self.ollama_client.generate_quote(
                model=model_value,
                category=category_value,
                custom_prompt=custom_prompt_value,
                system_prompt=system_prompt_value,
                context=context_value,
                formatting=formatting_value,
            )

            # END: Total processing timing
            total_end = time.time()
            total_processing_time_ms = round((total_end - total_start) * 1000, 2)
            
            # Debug: Log raw timing values
            elapsed_seconds = total_end - total_start
            _LOGGER.debug("Raw timing - total_start: %s, total_end: %s, elapsed_seconds: %s, total_processing_time_ms: %s", 
                         total_start, total_end, elapsed_seconds, total_processing_time_ms)
            
            # Ensure minimum processing time (at least 0.1ms)
            if total_processing_time_ms <= 0:
                _LOGGER.warning("Total processing time was %sms, setting to minimum 0.1ms", total_processing_time_ms)
                total_processing_time_ms = 0.1
            
            # Add total timing to the data
            quote_data[ATTR_TOTAL_PROCESSING_TIME_MS] = total_processing_time_ms
            
            # Debug: Log quote_data keys and timing values
            api_time = quote_data.get(ATTR_GENERATION_TIME_MS, 0)
            _LOGGER.debug("Quote data timing - API: %s, Total (after assignment): %s, Quote data keys: %s", 
                         api_time, quote_data.get(ATTR_TOTAL_PROCESSING_TIME_MS), list(quote_data.keys()))

            # Validate timing measurements
            if total_processing_time_ms < api_time:
                _LOGGER.warning("Timing inconsistency detected: total_time (%sms) < api_time (%sms). Using api_time as total.", 
                               total_processing_time_ms, api_time)
                total_processing_time_ms = api_time
                quote_data[ATTR_TOTAL_PROCESSING_TIME_MS] = total_processing_time_ms
            
            overhead_time = total_processing_time_ms - api_time
            _LOGGER.info("Quote generated - API: %.2fms, Total: %.2fms, Overhead: %.2fms (model=%s, category=%s)", 
                        api_time, total_processing_time_ms, overhead_time,
                        quote_data.get("model"), quote_data.get("category"))
            
            # Reset failure count on successful quote generation
            self._failure_count = 0
            self._record_connection_check(True)
            
            self._last_quote_data = quote_data
            
            # Debug: Final check before returning data
            _LOGGER.debug("Coordinator returning data with timing - API: %s, Total: %s", 
                         quote_data.get(ATTR_GENERATION_TIME_MS), quote_data.get(ATTR_TOTAL_PROCESSING_TIME_MS))
            
            return quote_data

        except Exception as e:
            # Even for errors, track timing for performance analysis
            total_end = time.time()
            error_time_ms = round((total_end - total_start) * 1000, 2)
            
            _LOGGER.error("Error updating motivational quote data (took %sms): %s", error_time_ms, e)
            
            # Track failure for system health metrics
            self._failure_count += 1
            self._record_connection_check(False)
            
            # Return last known data or fallback with timing information
            if self._last_quote_data:
                fallback_data = self._last_quote_data.copy()
                fallback_data[ATTR_TOTAL_PROCESSING_TIME_MS] = error_time_ms
                fallback_data[ATTR_GENERATION_TIME_MS] = 0  # No successful API call
                return fallback_data
            
            return {
                "quote": "Focus on progress, not perfection. Small consistent actions create extraordinary results.",
                "raw_response": "Fallback quote",
                "timestamp": asyncio.get_event_loop().time(),
                "system_prompt": "Fallback system prompt",
                "context": "",
                "model": "fallback",
                "category": "Productivity & Focus",
                "char_count": 0,
                "word_count": 0,
                "source": "fallback",
                "api_status": "disconnected",
                ATTR_TOTAL_PROCESSING_TIME_MS: error_time_ms,
                ATTR_GENERATION_TIME_MS: 0,
            }

    async def generate_quote_manual(
        self,
        category: Optional[str] = None,
        model: Optional[str] = None,
        custom_prompt: Optional[str] = None,
        system_prompt: Optional[str] = None,
    ) -> Optional[Dict[str, Any]]:
        """Manually generate a quote with specific parameters."""
        # START: Manual total processing timing
        total_start = time.time()
        
        try:
            # Get current configuration (including options)
            current_config = self._get_current_config()
            
            # Use provided parameters or fall back to current values
            category_value = category or current_config.get("default_category", "Productivity & Focus")
            model_value = model or current_config.get("default_model", "llama3.2")

            _LOGGER.info("Manual quote generation: model=%s, category=%s, custom_prompt=%s", 
                        model_value, category_value, custom_prompt)

            quote_data = await self.ollama_client.generate_quote(
                model=model_value,
                category=category_value,
                custom_prompt=custom_prompt,
                system_prompt=system_prompt,
            )

            # END: Manual total processing timing
            total_end = time.time()
            total_processing_time_ms = round((total_end - total_start) * 1000, 2)
            
            # Debug: Log manual timing values
            elapsed_seconds = total_end - total_start
            _LOGGER.debug("Manual timing - total_start: %s, total_end: %s, elapsed_seconds: %s, total_processing_time_ms: %s", 
                         total_start, total_end, elapsed_seconds, total_processing_time_ms)
            
            # Ensure minimum processing time (at least 0.1ms)
            if total_processing_time_ms <= 0:
                _LOGGER.warning("Manual total processing time was %sms, setting to minimum 0.1ms", total_processing_time_ms)
                total_processing_time_ms = 0.1
            
            # Add total timing to the manual data
            quote_data[ATTR_TOTAL_PROCESSING_TIME_MS] = total_processing_time_ms
            
            # Validate timing measurements for manual generation
            api_time = quote_data.get(ATTR_GENERATION_TIME_MS, 0)
            if total_processing_time_ms < api_time:
                _LOGGER.warning("Manual timing inconsistency: total_time (%sms) < api_time (%sms). Using api_time as total.", 
                               total_processing_time_ms, api_time)
                total_processing_time_ms = api_time
                quote_data[ATTR_TOTAL_PROCESSING_TIME_MS] = total_processing_time_ms
            
            overhead_time = total_processing_time_ms - api_time
            _LOGGER.info("Manual quote generated - API: %.2fms, Total: %.2fms, Overhead: %.2fms (model=%s, category=%s)", 
                        api_time, total_processing_time_ms, overhead_time,
                        quote_data.get("model"), quote_data.get("category"))

            # Reset failure count on manual success
            self._failure_count = 0
            self._record_connection_check(True)

            self._last_quote_data = quote_data
            
            # Debug: Final check before updating coordinator data
            _LOGGER.debug("Manual coordinator updating data with timing - API: %s, Total: %s", 
                         quote_data.get(ATTR_GENERATION_TIME_MS), quote_data.get(ATTR_TOTAL_PROCESSING_TIME_MS))
            
            # Update coordinator data directly and notify listeners
            # instead of triggering another refresh which would make another API call
            self.data = quote_data
            self.async_update_listeners()
            
            return quote_data

        except Exception as e:
            # Even for manual errors, track timing for performance analysis
            total_end = time.time()
            error_time_ms = round((total_end - total_start) * 1000, 2)
            
            _LOGGER.error("Error manually generating quote (took %sms): %s", error_time_ms, e)
            
            # Track failure for system health metrics
            self._failure_count += 1
            self._record_connection_check(False)
            
            return None
    
    def _get_current_config(self) -> Dict[str, Any]:
        """Get the current configuration, merging options with initial config."""
        # Start with initial config
        current_config = self.config.copy()
        
        _LOGGER.debug("Initial config: %s", current_config)
        
        # Override with options if available
        if self.config_entry and self.config_entry.options:
            _LOGGER.debug("Available options: %s", self.config_entry.options)
            current_config.update(self.config_entry.options)
            
            # Update refresh interval if it changed
            new_refresh_interval = self.config_entry.options.get("refresh_interval")
            if new_refresh_interval and new_refresh_interval != self.config.get("refresh_interval"):
                self.update_interval = timedelta(seconds=new_refresh_interval)
                _LOGGER.info("Updated refresh interval to %s seconds", new_refresh_interval)
        else:
            _LOGGER.debug("No options available or config_entry is None")
            
        _LOGGER.info("Current merged config: model=%s, category=%s, prompt=%s", 
                    current_config.get("default_model"), 
                    current_config.get("default_category"),
                    current_config.get("default_prompt"))
            
        return current_config

    def _record_connection_check(self, success: bool) -> None:
        """Record a connection check result for uptime calculation."""
        current_time = time.time()
        self._last_connection_check = current_time
        # Keep only last 100 checks to prevent memory growth
        self._connection_checks.append((current_time, success))
        if len(self._connection_checks) > 100:
            self._connection_checks = self._connection_checks[-100:]

    def _get_failure_count(self) -> int:
        """Get the current consecutive failure count."""
        return self._failure_count

    def _get_last_connection_check(self) -> Optional[str]:
        """Get the last connection check time as ISO string."""
        if self._last_connection_check:
            return datetime.fromtimestamp(self._last_connection_check).isoformat()
        return None

    def _calculate_uptime(self) -> float:
        """Calculate uptime percentage based on recent connection checks."""
        if not self._connection_checks:
            return 100.0
        
        successful_checks = sum(1 for _, success in self._connection_checks if success)
        total_checks = len(self._connection_checks)
        return round((successful_checks / total_checks) * 100.0, 2)

    async def _get_available_models(self) -> list:
        """Get available models from Ollama server with caching."""
        current_time = time.time()
        
        # Return cached models if still valid
        if (self._cached_available_models and 
            current_time - self._models_cache_time < self._models_cache_duration):
            _LOGGER.debug("Using cached available models: %s", self._cached_available_models)
            return self._cached_available_models
        
        # Fetch fresh models
        try:
            models = await self.ollama_client.get_available_models()
            self._cached_available_models = models
            self._models_cache_time = current_time
            _LOGGER.debug("Fetched fresh available models: %s", models)
            return models
        except Exception as e:
            _LOGGER.error("Error getting available models: %s", e)
            # Return cached models even if expired, better than nothing
            if self._cached_available_models:
                _LOGGER.debug("Returning expired cached models due to error: %s", self._cached_available_models)
                return self._cached_available_models
            return []

    def invalidate_models_cache(self):
        """Invalidate the models cache to force a fresh fetch on next request."""
        self._models_cache_time = 0
        _LOGGER.debug("Models cache invalidated")


class MotivationalQuoteSensor(CoordinatorEntity, SensorEntity):
    """Main motivational quote sensor."""

    def __init__(self, coordinator: MotivationalQuotesCoordinator, name: str, entry_id: str):
        """Initialize the sensor."""
        super().__init__(coordinator)
        self._attr_name = name
        self._attr_unique_id = f"{entry_id}_motivational_quote_sensor"
        self._attr_icon = "mdi:format-quote-close"

    def _validate_main_sensor_attributes(self, attributes: Dict[str, Any]) -> None:
        """Validate that critical frontend attributes are present."""
        required_attrs = [
            "current_category", "current_model", "current_prompt",
            "current_system_prompt", "current_context", "current_formatting",
            "category", "model", "source", "api_status"
        ]
        missing = [attr for attr in required_attrs if attr not in attributes]
        if missing:
            _LOGGER.error("Missing critical attributes in main sensor: %s", missing)

    @property
    def native_value(self) -> StateType:
        """Return the native value of the sensor."""
        if self.coordinator.data:
            return self.coordinator.data.get(ATTR_QUOTE, "No quote available")
        return "No quote available"

    @property
    def extra_state_attributes(self) -> Dict[str, Any]:
        """Return entity specific state attributes."""
        if not self.coordinator.data:
            return {}

        data = self.coordinator.data
        # Get current configuration for frontend
        current_config = self.coordinator._get_current_config()
        
        # Get effective values that would be used for quote generation
        category_value = current_config.get("default_category", "Productivity & Focus")
        model_value = current_config.get("default_model", "llama3.2")
        custom_prompt_value = current_config.get("default_prompt", None)
        system_prompt_value = current_config.get("default_system_prompt", None)
        context_value = current_config.get("default_context", None)
        formatting_value = current_config.get("default_formatting", DEFAULT_FORMATTING)
        
        # Calculate effective system prompt (updated to match ollama_client.py - includes formatting)
        if not system_prompt_value:
            if category_value == "Custom Prompt":
                base_system_prompt = "You are a motivational coach. Generate only the quote text without any additional formatting or attribution."
            else:
                base_system_prompt = "You are a motivational coach specializing in productivity. Generate only the quote text without any additional formatting, quotation marks, or attribution."
            
            # Add formatting instructions to system prompt if provided
            if formatting_value and formatting_value.strip():
                effective_system_prompt = f"{base_system_prompt} Apply the following formatting style: {formatting_value.strip()}"
            else:
                effective_system_prompt = base_system_prompt
        else:
            # If custom system prompt provided, append formatting if available
            if formatting_value and formatting_value.strip():
                effective_system_prompt = f"{system_prompt_value} Apply the following formatting style: {formatting_value.strip()}"
            else:
                effective_system_prompt = system_prompt_value
        
        # Calculate effective context (same logic as ollama_client.py)
        from .const import CATEGORY_CONTEXTS
        if not context_value:
            effective_context = CATEGORY_CONTEXTS.get(category_value, "")
        else:
            effective_context = context_value
        
        # Calculate effective prompt (updated to match ollama_client.py - no formatting in prompt)
        if custom_prompt_value:
            effective_prompt = custom_prompt_value
        else:
            effective_prompt = f"Generate a motivational quote in one line {effective_context}"
            effective_prompt = effective_prompt.strip()
        
        # Calculate effective formatting (separate from prompt)
        # Use custom formatting if provided, otherwise use DEFAULT_FORMATTING, but only when not using custom prompt
        if custom_prompt_value:
            # When using custom prompt, don't apply default formatting unless explicitly set
            effective_formatting = formatting_value if formatting_value != DEFAULT_FORMATTING else ""
        else:
            # When using standard prompts, use the configured formatting (including default)
            effective_formatting = formatting_value
        
        # Get available models from the coordinator's cache (synchronous access)
        available_models = self.coordinator._cached_available_models

        attributes = {
            ATTR_CATEGORY: data.get(ATTR_CATEGORY),
            ATTR_MODEL: data.get(ATTR_MODEL),
            ATTR_SOURCE: data.get(ATTR_SOURCE),
            ATTR_API_STATUS: data.get(ATTR_API_STATUS),
            "last_updated": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            # Add current configuration for frontend reference (showing effective values)
            "current_category": category_value,
            "current_model": model_value,
            "current_prompt": effective_prompt,
            "current_system_prompt": effective_system_prompt,
            "current_context": effective_context,
            "current_formatting": effective_formatting,
            # Add available models for frontend use
            "available_models": available_models,
        }

        # Add temporary logging to track attribute usage (Step 1)
        _LOGGER.debug("Main sensor %s attributes: %s", self._attr_name, list(attributes.keys()))
        
        # Debug log the effective values to verify they're populated correctly
        _LOGGER.info("Effective values - prompt: %s, system_prompt: %s, context: %s, formatting: %s", 
                    effective_prompt[:100] if effective_prompt else "None",
                    effective_system_prompt[:100] if effective_system_prompt else "None", 
                    effective_context[:100] if effective_context else "None",
                    effective_formatting if effective_formatting else "None")
        _LOGGER.debug("Formatting separation - formatting in system_prompt: %s, separate formatting field: %s",
                     "Yes" if formatting_value and formatting_value.strip() else "No",
                     effective_formatting)
        
        # Validate critical attributes
        self._validate_main_sensor_attributes(attributes)
        
        return attributes



class MotivationalQuoteDataSensor(CoordinatorEntity, SensorEntity):
    """Structured motivational quote data sensor."""

    def __init__(self, coordinator: MotivationalQuotesCoordinator, name: str, entry_id: str):
        """Initialize the sensor."""
        super().__init__(coordinator)
        self._attr_name = name
        self._attr_unique_id = f"{entry_id}_motivational_quote_data_sensor"
        self._attr_icon = "mdi:database"

    @property
    def native_value(self) -> StateType:
        """Return the native value of the sensor."""
        if self.coordinator.data:
            return f"Quote: {self.coordinator.data.get(ATTR_QUOTE, 'No quote')[:50]}..."
        return "No data available"

    @property
    def extra_state_attributes(self) -> Dict[str, Any]:
        """Return entity specific state attributes."""
        if not self.coordinator.data:
            return {}

        data = self.coordinator.data
        
        # Debug: Log data sensor timing values
        gen_time = data.get(ATTR_GENERATION_TIME_MS, 0)
        total_time = data.get(ATTR_TOTAL_PROCESSING_TIME_MS, 0)
        _LOGGER.debug("Data sensor reading timing - API: %s, Total: %s, Data keys: %s", 
                     gen_time, total_time, list(data.keys()) if data else "None")
        
        return {
            # QUOTE CONTENT ANALYSIS
            ATTR_QUOTE: data.get(ATTR_QUOTE),
            ATTR_CHAR_COUNT: data.get(ATTR_CHAR_COUNT),
            ATTR_WORD_COUNT: data.get(ATTR_WORD_COUNT),
            
            # TECHNICAL GENERATION DETAILS (moved from eliminated Raw sensor)
            ATTR_TIMESTAMP: data.get(ATTR_TIMESTAMP),
            ATTR_RAW_RESPONSE: data.get(ATTR_RAW_RESPONSE),  # For debugging
            
            # PERFORMANCE METRICS
            ATTR_GENERATION_TIME_MS: gen_time,
            ATTR_TOTAL_PROCESSING_TIME_MS: total_time,
            
            # REMOVED DUPLICATES (available in main sensor):
            # ATTR_CATEGORY: DUPLICATE
            # ATTR_MODEL: DUPLICATE
            # ATTR_SYSTEM_PROMPT: DUPLICATE (available as "current_system_prompt" in main sensor)
            # ATTR_CONTEXT: DUPLICATE (available as "current_context" in main sensor)
        }


class MotivationalQuoteStatusSensor(CoordinatorEntity, SensorEntity):
    """Motivational quote status sensor."""

    def __init__(self, coordinator: MotivationalQuotesCoordinator, name: str, entry_id: str):
        """Initialize the sensor."""
        super().__init__(coordinator)
        self._attr_name = name
        self._attr_unique_id = f"{entry_id}_motivational_quote_status_sensor"
        self._attr_icon = "mdi:information-outline"
        self._available_models_count = 0

    @property
    def native_value(self) -> StateType:
        """Return the native value of the sensor."""
        if self.coordinator.data:
            return self.coordinator.data.get(ATTR_API_STATUS, "unknown")
        return "unknown"

    @property  
    def extra_state_attributes(self) -> Dict[str, Any]:
        """Return entity specific state attributes."""
        if not self.coordinator.data:
            return {}

        return {
            # SYSTEM STATUS (remove duplicates)
            ATTR_OLLAMA_HOST: f"{self.coordinator.ollama_client.host}:{self.coordinator.ollama_client.port}",
            ATTR_LAST_CONNECTION_CHECK: self.coordinator._get_last_connection_check() or "Never",
            ATTR_CONSECUTIVE_FAILURES: self.coordinator._get_failure_count(),
            ATTR_UPTIME_PERCENTAGE: self.coordinator._calculate_uptime(),
            ATTR_AVAILABLE_MODELS_COUNT: getattr(self, '_available_models_count', 0),
            
            # REMOVED DUPLICATES (available in main sensor):
            # ATTR_SOURCE: DUPLICATE
            # ATTR_MODEL: DUPLICATE  
            # ATTR_CATEGORY: DUPLICATE
        }

    async def async_update(self) -> None:
        """Update the sensor with available models count and perform connection check."""
        await super().async_update()
        
        # Perform independent connection check for status sensor
        try:
            connection_ok = await self.coordinator.ollama_client.test_connection()
            if connection_ok:
                # Get available models count asynchronously
                models = await self.coordinator._get_available_models()
                self._available_models_count = len(models)
                # Record successful connection check (but don't reset quote generation failure count)
                self.coordinator._record_connection_check(True)
                _LOGGER.debug("Status sensor connection check: SUCCESS - %d models available", len(models))
            else:
                self._available_models_count = 0
                # Record failed connection check (but only increment failure count if no recent quote generation)
                self.coordinator._record_connection_check(False)
                # Only increment failure count if this is a pure status check failure (no recent quote activity)
                if not hasattr(self.coordinator, '_recent_quote_activity'):
                    self.coordinator._failure_count += 1
                _LOGGER.debug("Status sensor connection check: FAILED - connection test returned False")
        except Exception as e:
            self._available_models_count = 0
            # Record failed connection check
            self.coordinator._record_connection_check(False)
            # Only increment failure count if this is a pure status check failure (no recent quote activity)
            if not hasattr(self.coordinator, '_recent_quote_activity'):
                self.coordinator._failure_count += 1
            _LOGGER.debug("Status sensor connection check: ERROR - %s", e)
