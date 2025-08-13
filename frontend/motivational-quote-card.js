import {
  LitElement,
  html,
  css,
} from "https://unpkg.com/lit@3.0.0/index.js?module";

export class MotivationalQuoteCard extends LitElement {
  static get properties() {
    return {
      hass: {},
      config: {},
      _loading: { state: true },
      _showSettings: { state: true },
    };
  }

  constructor() {
    super();
    this._loading = false;
    this._showSettings = false;
    this._cachedQuote = null;
    this._cachedStatus = null;
    this._lastEntityState = null;
  }

  static getConfigElement() {
    try {
      return document.createElement("motivational-quote-card-editor");
    } catch (error) {
      console.error("Failed to create config element:", error);
      return null;
    }
  }

  static getStubConfig() {
    return {
      entity: "sensor.motivational_quote",
      title: "Daily Motivation",
      show_header: true,
      quote_size: "large",
      refresh_interval: 3600,
      show_status: false,
      default_category: "Productivity & Focus",
      default_model: "llama3.2", // This will be dynamically updated when the card loads
      default_prompt: "",
      default_system_prompt: "",
      default_context: "",
      default_formatting: "",
    };
  }

  setConfig(config) {
    if (!config.entity) {
      throw new Error("You need to define an entity");
    }
    
    // Preserve existing config values when updating
    const newConfig = {
      title: "Daily Motivation",
      show_header: true,
      quote_size: "large",
      refresh_interval: 3600,
      show_status: false,
      default_category: "Productivity & Focus",
      default_model: "llama3.2",
      default_prompt: "",
      default_system_prompt: "",
      default_context: "",
      default_formatting: "",
      ...config,
    };
    
    // If we already have a config, preserve any dynamic changes
    if (this.config) {
      newConfig.default_category = config.default_category || this.config.default_category || newConfig.default_category;
      newConfig.default_model = config.default_model || this.config.default_model || newConfig.default_model;
      newConfig.default_prompt = config.default_prompt || this.config.default_prompt || newConfig.default_prompt;
      newConfig.default_system_prompt = config.default_system_prompt || this.config.default_system_prompt || newConfig.default_system_prompt;
      newConfig.default_context = config.default_context || this.config.default_context || newConfig.default_context;
      newConfig.default_formatting = config.default_formatting || this.config.default_formatting || newConfig.default_formatting;
    }
    
    this.config = newConfig;

  }

  getCardSize() {
    return 3;
  }

  shouldUpdate(changedProps) {
    if (!this.config) {
      return false;
    }
    
    // Always update if config or internal state changes
    if (changedProps.has("config") || changedProps.has("_loading") || changedProps.has("_showSettings")) {
      // Clear cache when config changes
      if (changedProps.has("config")) {
        this._cachedQuote = null;
        this._cachedStatus = null;
        this._lastEntityState = null;
      }
      return true;
    }
    
    // Efficient check for entity state changes
    if (changedProps.has("hass") && this.config.entity) {
      const oldHass = changedProps.get("hass");
      const newHass = this.hass;
      
      if (oldHass && newHass) {
        const oldState = oldHass.states[this.config.entity];
        const newState = newHass.states[this.config.entity];
        
        // Only update if the entity state actually changed
        if (oldState?.last_updated !== newState?.last_updated) {
          // Clear cache when entity state changes
          this._cachedQuote = null;
          this._cachedStatus = null;
          this._lastEntityState = null;
          return true;
        }
      }
    }
    
    return false;
  }

  async _handleRefresh() {
    if (!this.config.entity) return;

    this._loading = true;
    // Clear cache before refresh to ensure fresh data
    this._cachedQuote = null;
    this._cachedStatus = null;
    this._lastEntityState = null;
    const previousQuote = this._getQuoteText();


    try {
      // Use the integration's service to generate a new quote
      await this.hass.callService("motivational_quotes", "generate_quote", {
        category: this._getCurrentCategory(),
        model: this._getCurrentModel(),
        custom_prompt: this._getCurrentPrompt(),
        system_prompt: this._getCurrentSystem(),
        context: this._getCurrentContext(),
        formatting: this._getCurrentFormatting(),
      });

      // Poll until the quote has changed, or timeout after X ms
      const maxWait = 8000; // Maximum 8 seconds
      const interval = 500;
      let waited = 0;

      const waitForQuoteChange = async () => {
        return new Promise((resolve) => {
          const check = () => {
            const newQuote = this._getQuoteText();

            if (newQuote !== previousQuote && newQuote !== "Quote not available") {

              resolve();
            } else if (waited >= maxWait) {

              resolve(); // Timeout, just stop loading anyway
            } else {
              waited += interval;
              setTimeout(check, interval);
            }
          };
          check();
        });
      };

      await waitForQuoteChange();
      
      // Force a re-render after quote change
      this.requestUpdate();
    } catch (error) {
      console.error("Failed to refresh quote:", error);
    }

    this._loading = false;
  }

  async _handleCategorySelect(category) {
    try {
      // Update the default category without generating a new quote
      this.config.default_category = category;
      
      // Immediately update the visual state of category buttons for instant feedback
      this._updateCategoryButtonsVisualState(category);
      
      // Force a re-render to update the UI
      this.requestUpdate();
      

    } catch (error) {
      console.error("Failed to update category:", error);
    }
  }

  async _handleModelSelect(e) {
    const model = e.target.value;
    try {
      // Update the default model without generating a new quote
      this.config.default_model = model;
      
      // Force a re-render to update the UI
      this.requestUpdate();
      

    } catch (error) {
      console.error("Failed to update model:", error);
    }
  }

  async _handleSystemPromptUpdate(value) {
    try {
      // Update the default system prompt
      this.config.default_system_prompt = value;
      
      // Force re-render to update status information
      this.requestUpdate();
    } catch (error) {
      console.error("Failed to update system prompt:", error);
    }
  }

  async _handleContextPromptUpdate(value) {
    try {
      // Update the default context prompt
      this.config.default_context = value;
      
      // Force re-render to update status information
      this.requestUpdate();
    } catch (error) {
      console.error("Failed to update context prompt:", error);
    }
  }

  async _handleFormattingPromptUpdate(value) {
    try {
      // Update the default formatting prompt
      this.config.default_formatting = value;
      
      // Force re-render to update status information
      this.requestUpdate();
    } catch (error) {
      console.error("Failed to update formatting prompt:", error);
    }
  }

  async _handleCustomPromptUpdate(prompt) {
    try {
      // Update the default custom prompt without auto-refresh
      this.config.default_prompt = prompt;
      

    } catch (error) {
      console.error("Failed to update custom prompt:", error);
    }
  }

  _toggleSettings() {
    this._showSettings = !this._showSettings;
  }

  _updateCategoryButtonsVisualState(selectedCategory) {
    // Immediately update visual state of category buttons without waiting for full re-render
    requestAnimationFrame(() => {
      const buttons = this.shadowRoot?.querySelectorAll('.category-btn');
      if (buttons) {
        buttons.forEach(button => {
          const categoryText = button.querySelector('.category-text')?.textContent;
          if (categoryText === selectedCategory) {
            button.classList.add('active');
          } else {
            button.classList.remove('active');
          }
        });
      }
    });
  }

  _getQuoteText() {
    if (!this.hass || !this.hass.states || !this.config || !this.config.entity) {
      console.warn("Missing required data for quote:", { hass: !!this.hass, states: !!this.hass?.states, config: !!this.config, entity: this.config?.entity });
      return "Quote not available";
    }
    
    const state = this.hass.states[this.config.entity];
    if (!state) {
      console.warn("Entity not found:", this.config.entity);
      console.log("Available entities:", Object.keys(this.hass.states).filter(k => k.includes('quote')));
      return "Quote not available";
    }
    
    // Cache the quote if entity state hasn't changed
    if (this._lastEntityState === state.last_updated && this._cachedQuote !== null) {
      return this._cachedQuote;
    }

    
    // Try multiple possible locations for the quote text
    let quoteText = null;
    
    // First try the state itself (if not unavailable/unknown)
    if (state.state && state.state !== "unavailable" && state.state !== "unknown") {
      quoteText = state.state;
    }
    // Then try various attribute names
    else if (state.attributes?.quote) {
      quoteText = state.attributes.quote;
    }
    else if (state.attributes?.text) {
      quoteText = state.attributes.text;
    }
    else if (state.attributes?.message) {
      quoteText = state.attributes.message;
    }
    else if (state.attributes?.value) {
      quoteText = state.attributes.value;
    }
    
    if (!quoteText || quoteText === "unavailable" || quoteText === "unknown") {
      console.warn("No valid quote found in entity:", this.config.entity, "State:", state.state, "Attributes:", state.attributes);
      quoteText = "Quote not available - entity state is: " + state.state;
    }
    
    // Cache the result
    this._cachedQuote = quoteText;
    this._lastEntityState = state.last_updated;

    return quoteText;
  }

  _getStatusInfo() {
    if (!this.hass || !this.hass.states || !this.config || !this.config.entity) {
      return {};
    }
    
    const state = this.hass.states[this.config.entity];
    
    if (!state) {
      console.warn("Main entity not found for status:", this.config.entity);
      return {};
    }
    
    // Cache the status if entity state hasn't changed
    if (this._lastEntityState === state.last_updated && this._cachedStatus !== null) {
      return this._cachedStatus;
    }
    
    // Get timing information from the data sensor
    const dataEntityName = this.config.entity.replace('motivational_quote', 'motivational_quote_data');
    const dataState = this.hass.states[dataEntityName];
    
    // Get basic status information
    const status = {
      lastUpdated: state.attributes?.last_updated || state.last_updated || "Unknown",
      source: state.attributes?.source || "Local LLM",
      apiStatus: state.attributes?.api_status || (state.state !== "unavailable" ? "Connected" : "Disconnected"),
      model: state.attributes?.model || this.config.default_model || "Unknown",
      generationTime: dataState?.attributes?.total_processing_time_ms ? `${dataState.attributes.total_processing_time_ms}ms` : "N/A",
    };
    
    // Cache the result
    this._cachedStatus = status;

    
    return status;
  }

  _getCurrentCategory() {
    // Prioritize local config (user's current selection) over sensor attributes
    if (this.config.default_category) {
      return this.config.default_category;
    }
    // Fallback to sensor attributes if no local config
    const entity = this.hass.states[this.config.entity];
    if (entity && entity.attributes && entity.attributes.current_category) {
      return entity.attributes.current_category;
    }
    return "Productivity & Focus";
  }

  _getCurrentModel() {
    const entity = this.hass.states[this.config.entity];
    const availableModels = entity?.attributes?.available_models || [];
    
    // Prioritize local config (user's current selection) over sensor attributes
    if (this.config.default_model) {
      const model = this.config.default_model;
      // Verify the model is still available, if not use first available
      if (availableModels.length > 0 && !availableModels.includes(model)) {
        console.warn(`Model ${model} not available, switching to ${availableModels[0]}`);
        this.config.default_model = availableModels[0];
        return availableModels[0];
      }
      return model;
    }
    // Fallback to sensor attributes if no local config
    if (entity && entity.attributes && entity.attributes.current_model) {
      const model = entity.attributes.current_model;
      // Verify the model is still available, if not use first available
      if (availableModels.length > 0 && !availableModels.includes(model)) {
        console.warn(`Model ${model} not available, switching to ${availableModels[0]}`);
        return availableModels[0];
      }
      return model;
    }
    // Final fallback - use first available model or hardcoded default
    const model = availableModels.length > 0 ? availableModels[0] : "llama3.2";
    return model;
  }

  _getCurrentPrompt() {
    // Prioritize local config (user's current selection) over sensor attributes
    if (this.config.default_prompt !== undefined && this.config.default_prompt !== null) {
      return this.config.default_prompt;
    }
    // Fallback to sensor attributes if no local config
    const entity = this.hass.states[this.config.entity];
    if (entity && entity.attributes && entity.attributes.current_prompt) {
      return entity.attributes.current_prompt;
    }
    return "";
  }

  _getCurrentSystem() {
    // Prioritize local config (user's current selection) over sensor attributes
    if (this.config.default_system_prompt !== undefined && this.config.default_system_prompt !== null) {
      return this.config.default_system_prompt;
    }
    // Fallback to sensor attributes if no local config
    const entity = this.hass.states[this.config.entity];
    if (entity && entity.attributes && entity.attributes.current_system_prompt) {
      return entity.attributes.current_system_prompt;
    }
    return "";
  }

  _getCurrentContext() {
    // Prioritize local config (user's current selection) over sensor attributes
    if (this.config.default_context !== undefined && this.config.default_context !== null) {
      return this.config.default_context;
    }
    // Fallback to sensor attributes if no local config
    const entity = this.hass.states[this.config.entity];
    if (entity && entity.attributes && entity.attributes.current_context) {
      return entity.attributes.current_context;
    }
    return "";
  }

  _getCurrentFormatting() {
    // Prioritize local config (user's current selection) over sensor attributes
    if (this.config.default_formatting !== undefined && this.config.default_formatting !== null) {
      return this.config.default_formatting;
    }
    // Fallback to sensor attributes if no local config
    const entity = this.hass.states[this.config.entity];
    if (entity && entity.attributes && entity.attributes.current_formatting) {
      return entity.attributes.current_formatting;
    }
    return "";
  }

  _getSizeClass() {
    switch (this.config.quote_size) {
      case "small": return "quote-small";
      case "medium": return "quote-medium";
      case "large": return "quote-large";
      case "extra-large": return "quote-extra-large";
      default: return "quote-large";
    }
  }

  _getCategoryIcon(category) {
    const icons = {
      "Productivity & Focus": "mdi:target",
      "Anti-Procrastination": "mdi:lightning-bolt",
      "Humorous Motivation": "mdi:emoticon-happy",
      "Leadership & Growth": "mdi:crown",
      "Resilience & Persistence": "mdi:arm-flex",
      "Creative Inspiration": "mdi:palette",
      "Custom Prompt": "mdi:wrench"
    };
    return icons[category] || "mdi:lightbulb";
  }

  async _applyAllCustomPrompts() {
    const systemTextarea = this.shadowRoot.querySelector('.system-prompt-textarea');
    const contextTextarea = this.shadowRoot.querySelector('.context-prompt-textarea');
    const formattingTextarea = this.shadowRoot.querySelector('.formatting-prompt-textarea');
    
    // Create an array of promises for all updates
    const updates = [];
    
    if (systemTextarea && systemTextarea.value.trim()) {
      updates.push(this._handleSystemPromptUpdate(systemTextarea.value.trim()));
    }
    if (contextTextarea && contextTextarea.value.trim()) {
      updates.push(this._handleContextPromptUpdate(contextTextarea.value.trim()));
    }
    if (formattingTextarea && formattingTextarea.value.trim()) {
      updates.push(this._handleFormattingPromptUpdate(formattingTextarea.value.trim()));
    }
    
    // Wait for all updates to complete
    await Promise.all(updates);
    
    // Trigger refresh with all current settings after a short delay
    setTimeout(() => {
      this.hass.callService("motivational_quotes", "generate_quote", {
        category: this._getCurrentCategory(),
        model: this._getCurrentModel(),
        custom_prompt: this._getCurrentPrompt(),
        system_prompt: this._getCurrentSystem(),
        context: this._getCurrentContext(),
        formatting: this._getCurrentFormatting(),
      });
    }, 500);
  }

  render() {
    if (!this.hass || !this.config) {
      return html``;
    }

    const quote = this._getQuoteText();
    const status = this._getStatusInfo();
    const currentCategory = this._getCurrentCategory();
    const currentModel = this._getCurrentModel();
    const currentSystem = this._getCurrentSystem();
    const currentContext = this._getCurrentContext();
    const currentFormatting = this._getCurrentFormatting();
    
    const categories = [
      "Productivity & Focus",
      "Anti-Procrastination", 
      "Humorous Motivation",
      "Leadership & Growth",
      "Resilience & Persistence",
      "Creative Inspiration",
      "Custom Prompt"
    ];

    // Get available models from the sensor, fallback to defaults if not available
    const entity = this.hass.states[this.config.entity];
    const availableModels = entity?.attributes?.available_models || [];
    const models = availableModels.length > 0 ? availableModels : [
      "llama3.2",
      "qwen3:1.7b"
    ];
    
    // Debug logging
    if (availableModels.length > 0) {
      console.debug("Using dynamic models from Ollama:", availableModels);
    } else {
      console.debug("Using fallback models, no dynamic models available");
    }

    return html`
      <ha-card>
        ${this.config.show_header
          ? html`
              <div class="card-header">
                <div class="header-content">
                  <ha-icon icon="mdi:lightbulb-outline" class="header-icon"></ha-icon>
                  <div class="title">${this.config.title}</div>
                </div>
                <div class="header-actions">
                  <mwc-icon-button
                    class="refresh-button"
                    @click=${this._handleRefresh}
                    .disabled=${this._loading}
                  >
                    <ha-icon
                      icon="mdi:refresh"
                      class="refresh-icon ${this._loading ? 'spinning' : ''}"
                    ></ha-icon>
                  </mwc-icon-button>
                  <mwc-icon-button
                    class="settings-button"
                    @click=${this._toggleSettings}
                  >
                    <ha-icon
                      icon="mdi:cog"
                      class="settings-icon ${this._showSettings ? 'active' : ''}"
                    ></ha-icon>
                  </mwc-icon-button>
                </div>
              </div>
            `
          : ""}

        <div class="card-content">
          <div class="quote-container">
            ${this._loading
              ? html`
                  <div class="loading-container">
                    <div class="loading-spinner"></div>
                    <div class="loading-text">Generating new inspiration...</div>
                  </div>
                `
              : html`
                  <div class="quote-text ${this._getSizeClass()}" key=${quote}>
                    ${quote}
                  </div>
                `}
          </div>

          ${this._showSettings
            ? html`
                <div class="settings-panel">
                  <div class="settings-header">
                    <ha-icon icon="mdi:cog" class="settings-panel-icon"></ha-icon>
                    <span>Settings</span>
                  </div>
                  <div class="settings-content">
                    
                    <!-- LLM Model Selection -->
                    <div class="setting-item">
                      <label>
                        <ha-icon icon="mdi:robot" class="setting-icon"></ha-icon>
                        LLM Model:
                      </label>
                      <select
                        .value=${currentModel}
                        @change=${this._handleModelSelect}
                      >
                        ${models.map(model => html`
                          <option value="${model}">${model}</option>
                        `)}
                      </select>
                    </div>
                    
                    <!-- Quote Text Size -->
                    <div class="setting-item">
                      <label>Quote Text Size:</label>
                      <select
                        .value=${this.config.quote_size}
                        @change=${this._updateQuoteSize}
                      >
                        <option value="small">Small</option>
                        <option value="medium">Medium</option>
                        <option value="large">Large</option>
                        <option value="extra-large">Extra Large</option>
                      </select>
                    </div>

                    <!-- Status Information Toggle -->
                    <div class="setting-item">
                      <label>
                        <input
                          type="checkbox"
                          .checked=${this.config.show_status}
                          @change=${this._updateShowStatus}
                        />
                        Show Status Information
                      </label>
                    </div>

                    <!-- Quote Categories Section -->
                    <div class="setting-section">
                      <div class="section-header">
                        <ha-icon icon="mdi:tag" class="section-icon"></ha-icon>
                        <span>Quote Categories</span>
                      </div>
                    </div>

                    <!-- Category Selection Buttons -->
                    <div class="category-buttons">
                      ${categories.map(category => html`
                        <mwc-button
                          class="category-btn ${currentCategory === category ? 'active' : ''}"
                          @click=${() => this._handleCategorySelect(category)}
                          .disabled=${this._loading}
                        >
                          <ha-icon icon="${this._getCategoryIcon(category)}"></ha-icon>
                          <span class="category-text">${category}</span>
                        </mwc-button>
                      `)}
                    </div>

                    <!-- Custom Prompt Editor (3 separate fields) -->
                    ${currentCategory === "Custom Prompt" ? html`
                      <div class="setting-section">
                        <div class="section-header">
                          <ha-icon icon="mdi:pencil" class="section-icon"></ha-icon>
                          <span>Custom Prompt Configuration</span>
                        </div>
                        
                        <!-- System Prompt -->
                        <div class="prompt-field">
                          <label class="prompt-label">
                            <ha-icon icon="mdi:cog" class="prompt-icon"></ha-icon>
                            System Prompt
                            <span class="char-count">${currentSystem.length}/255</span>
                          </label>
                          <textarea
                            class="system-prompt-textarea"
                            .value=${currentSystem}
                            placeholder="Define the AI's role and behavior..."
                            maxlength="255"
                            @input=${(e) => this._handleSystemPromptUpdate(e.target.value)}
                          ></textarea>
                        </div>
                        
                        <!-- Context Prompt -->
                        <div class="prompt-field">
                          <label class="prompt-label">
                            <ha-icon icon="mdi:text" class="prompt-icon"></ha-icon>
                            Context
                            <span class="char-count">${currentContext.length}/255</span>
                          </label>
                          <textarea
                            class="context-prompt-textarea"
                            .value=${currentContext}
                            placeholder="Describe the topic or focus area..."
                            maxlength="255"
                            @input=${(e) => this._handleContextPromptUpdate(e.target.value)}
                          ></textarea>
                        </div>
                        
                        <!-- Formatting Prompt -->
                        <div class="prompt-field">
                          <label class="prompt-label">
                            <ha-icon icon="mdi:format-text" class="prompt-icon"></ha-icon>
                            Formatting Instructions
                            <span class="char-count">${currentFormatting.length}/255</span>
                          </label>
                          <textarea
                            class="formatting-prompt-textarea"
                            .value=${currentFormatting}
                            placeholder="Specify length, style, and format..."
                            maxlength="255"
                            @input=${(e) => this._handleFormattingPromptUpdate(e.target.value)}
                          ></textarea>
                        </div>
                        
                        <div class="prompt-footer">
                          <mwc-button
                            raised
                            class="apply-prompt-btn"
                            @click=${this._applyAllCustomPrompts}
                            .disabled=${this._loading}
                          >
                            Apply & Generate
                          </mwc-button>
                        </div>
                      </div>
                    ` : ''}

                  </div>
                </div>
              `
            : ""}

          ${this.config.show_status
            ? html`
                <div class="status-panel">
                  <div class="status-header">
                    <ha-icon icon="mdi:information-outline" class="status-icon"></ha-icon>
                    <span>Status Information</span>
                  </div>
                  <div class="status-content">
                    <div class="status-item">
                      <span class="status-label">Last Updated:</span>
                      <span class="status-value">${status.lastUpdated}</span>
                    </div>
                    <div class="status-item">
                      <span class="status-label">LLM Model:</span>
                      <span class="status-value model-name">${status.model}</span>
                    </div>
                    <div class="status-item">
                      <span class="status-label">Generation Time:</span>
                      <span class="status-value ${status.generationTime === 'N/A' ? '' : 'generation-time'}">${status.generationTime}</span>
                    </div>
                    <div class="status-item">
                      <span class="status-label">Source:</span>
                      <span class="status-value ${status.source.toLowerCase()}">${status.source}</span>
                    </div>
                    <div class="status-item">
                      <span class="status-label">API Status:</span>
                      <span class="status-value ${status.apiStatus.toLowerCase()}">${status.apiStatus}</span>
                    </div>
                    <div class="status-item">
                      <span class="status-label">Category:</span>
                      <span class="status-value">${currentCategory}</span>
                    </div>
                  </div>
                </div>
              `
            : ""}
        </div>
      </ha-card>
    `;
  }

  _updateQuoteSize(e) {
    this.config = { ...this.config, quote_size: e.target.value };
    this.requestUpdate();
  }

  _updateShowStatus(e) {
    this.config = { ...this.config, show_status: e.target.checked };
    this.requestUpdate();
  }

  static get styles() {
    return css`
      :host {
        --accent-color: #00ff21;
        --card-background: var(--ha-card-background, var(--card-background-color, white));
        --primary-text: var(--primary-text-color, black);
        --secondary-text: var(--secondary-text-color, #888);
        --border-color: var(--divider-color, #e0e0e0);
      }

      ha-card {
        background: var(--card-background);
        border-radius: var(--ha-card-border-radius, 12px);
        box-shadow: var(--ha-card-box-shadow, 0 2px 8px rgba(0,0,0,0.1));
        overflow: hidden;
        transition: all 0.3s ease;
        min-height: 200px;
      }

      .card-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 16px 20px 12px 20px;
        border-bottom: 1px solid var(--border-color);
        background: var(--card-background);
      }

      .header-content {
        display: flex;
        align-items: center;
        gap: 12px;
      }

      .header-icon {
        color: var(--accent-color);
        --mdc-icon-size: 24px;
      }

      .title {
        font-size: 1.2em;
        font-weight: 500;
        color: var(--primary-text);
      }

      .header-actions {
        display: flex;
        gap: 4px;
      }

      .refresh-button,
      .settings-button {
        --mdc-icon-button-size: 40px;
        --mdc-icon-size: 20px;
        position: relative;
      }

      .refresh-icon,
      .settings-icon {
        width: 20px;
        height: 20px;
        display: flex;
        align-items: center;
        justify-content: center;
        position: relative;
      }

      .refresh-icon {
        color: var(--accent-color);
        transition: transform 0.3s ease;
      }

      .refresh-icon.spinning {
        animation: spin 1s linear infinite;
      }

      .settings-icon {
        color: var(--secondary-text);
        transition: all 0.3s ease;
      }

      .settings-icon.active {
        color: var(--accent-color);
        transform: rotate(90deg);
      }

      @keyframes spin {
        from { transform: rotate(0deg); }
        to { transform: rotate(360deg); }
      }

      .card-content {
        padding: 24px;
      }

      .quote-container {
        min-height: 120px;
        display: flex;
        align-items: center;
        justify-content: center;
        position: relative;
      }

      .quote-text {
        text-align: center;
        line-height: 1.5;
        color: var(--primary-text);
        font-style: italic;
        animation: fadeIn 0.5s ease-in;
        max-width: 100%;
        word-wrap: break-word;
      }

      .quote-small { font-size: 1.1em; }
      .quote-medium { font-size: 1.3em; }
      .quote-large { font-size: 1.5em; }
      .quote-extra-large { font-size: 1.8em; }

      @keyframes fadeIn {
        from { opacity: 0; transform: translateY(10px); }
        to { opacity: 1; transform: translateY(0); }
      }

      .loading-container {
        display: flex;
        flex-direction: column;
        align-items: center;
        gap: 16px;
        animation: fadeIn 0.3s ease-in;
      }

      .loading-spinner {
        width: 40px;
        height: 40px;
        border: 3px solid var(--border-color);
        border-top: 3px solid var(--accent-color);
        border-radius: 50%;
        animation: spin 1s linear infinite;
      }

      .loading-text {
        color: var(--secondary-text);
        font-size: 0.9em;
      }

      .settings-panel,
      .status-panel {
        margin-top: 20px;
        padding: 16px;
        background: var(--card-background);
        border: 1px solid var(--border-color);
        border-radius: 8px;
        animation: slideDown 0.3s ease-out;
      }

      @keyframes slideDown {
        from { opacity: 0; transform: translateY(-10px); }
        to { opacity: 1; transform: translateY(0); }
      }

      .settings-header,
      .status-header {
        display: flex;
        align-items: center;
        gap: 8px;
        font-weight: 500;
        color: var(--primary-text);
        margin-bottom: 16px;
      }

      .settings-panel-icon,
      .status-icon {
        color: var(--accent-color);
        --mdc-icon-size: 18px;
      }

      .settings-content {
        display: flex;
        flex-direction: column;
        gap: 16px;
      }

      .setting-item {
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 8px;
      }

      .setting-item label {
        color: var(--primary-text);
        font-size: 0.9em;
        display: flex;
        align-items: center;
        gap: 8px;
      }

      .setting-icon {
        color: var(--accent-color);
        --mdc-icon-size: 16px;
      }

      .setting-item select {
        background: var(--card-background);
        color: var(--primary-text);
        border: 1px solid var(--border-color);
        border-radius: 4px;
        padding: 4px 8px;
        font-size: 0.9em;
      }

      .setting-section {
        border-top: 1px solid var(--border-color);
        padding-top: 16px;
      }

      .section-header {
        display: flex;
        align-items: center;
        gap: 8px;
        font-weight: 500;
        color: var(--primary-text);
        margin-bottom: 12px;
      }

      .section-icon {
        color: var(--accent-color);
        --mdc-icon-size: 16px;
      }

      .current-category {
        display: flex;
        align-items: center;
        gap: 8px;
        margin-bottom: 12px;
        padding: 8px 12px;
        background: linear-gradient(135deg, rgba(200,200,200,0.1), rgba(200,200,200,0.05));
        border-radius: 6px;
        border: 1px solid var(--border-color);
      }

      .current-category.active {
        background: linear-gradient(135deg, rgba(0,255,33,0.15), rgba(0,255,33,0.05));
        border-color: var(--accent-color);
      }

      .current-category.active .category-value {
        color: var(--accent-color);
        font-weight: 600;
      }

      .current-category.active .category-value ha-icon {
        color: var(--accent-color);
      }

      .category-label {
        font-size: 0.85em;
        color: var(--secondary-text);
      }

      .category-value {
        display: flex;
        align-items: center;
        gap: 6px;
        font-weight: 500;
        color: var(--primary-text);
      }

      .category-buttons {
        display: grid;
        grid-template-columns: repeat(3, 1fr);
        gap: 10px;
        margin-top: 12px;
        padding: 12px;
        background: linear-gradient(135deg, rgba(0,0,0,0.02), rgba(0,0,0,0.01));
        border-radius: 8px;
        border: 1px solid var(--border-color);
      }

      .category-btn {
        --mdc-theme-primary: var(--primary-text);
        --mdc-button-outline-color: var(--border-color);
        padding: 10px 8px;
        min-height: 60px;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        gap: 6px;
        font-size: 0.75em;
        border-radius: 6px;
        background: var(--card-background);
        border: 1px solid var(--border-color);
        transition: all 0.2s ease;
      }

      .category-btn:hover:not(:disabled) {
        transform: translateY(-2px);
        box-shadow: 0 4px 8px rgba(0,0,0,0.1);
        border-color: var(--accent-color);
      }

      .category-btn.active {
        --mdc-button-outline-color: var(--accent-color);
        background: linear-gradient(135deg, rgba(0,255,33,0.12), rgba(0,255,33,0.03));
        border-color: var(--accent-color);
        color: var(--accent-color);
      }

      .category-btn.active ha-icon {
        color: var(--accent-color);
      }

      .category-btn ha-icon {
        --mdc-icon-size: 24px;
        color: var(--secondary-text);
        transition: color 0.2s ease;
      }

      .category-btn:hover:not(:disabled) ha-icon {
        color: var(--accent-color);
      }

      .category-text {
        font-size: 0.9em;
        text-align: center;
        line-height: 1.2;
        max-width: 100%;
        word-break: break-word;
      }

      /* Custom prompt fields styling */
      .prompt-field {
        margin-bottom: 16px;
      }

      .prompt-label {
        display: flex;
        align-items: center;
        gap: 8px;
        margin-bottom: 8px;
        color: var(--primary-text);
        font-size: 0.9em;
        font-weight: 500;
      }

      .prompt-label .char-count {
        margin-left: auto;
        font-size: 0.8em;
        color: var(--secondary-text);
        font-weight: normal;
      }

      .prompt-icon {
        color: var(--accent-color);
        --mdc-icon-size: 16px;
      }

      .system-prompt-textarea,
      .context-prompt-textarea,
      .formatting-prompt-textarea {
        width: 100%;
        min-height: 60px;
        padding: 10px;
        border: 1px solid var(--border-color);
        border-radius: 6px;
        background: var(--card-background);
        color: var(--primary-text);
        font-family: inherit;
        font-size: 0.85em;
        line-height: 1.4;
        resize: vertical;
        box-sizing: border-box;
      }

      .system-prompt-textarea:focus,
      .context-prompt-textarea:focus,
      .formatting-prompt-textarea:focus {
        outline: none;
        border-color: var(--accent-color);
        box-shadow: 0 0 0 1px var(--accent-color);
      }

      .prompt-footer {
        display: flex;
        justify-content: flex-end;
        margin-top: 16px;
        padding-top: 16px;
        border-top: 1px solid var(--border-color);
      }

      .apply-prompt-btn {
        --mdc-theme-primary: var(--accent-color);
        --mdc-theme-on-primary: white;
        position: relative;
        background: linear-gradient(135deg, #00ff21, #00cc1a) !important;
        color: white !important;
        font-weight: 600;
        font-size: 0.95em;
        padding: 12px 24px !important;
        border-radius: 25px !important;
        box-shadow: 0 4px 15px rgba(0, 255, 33, 0.3) !important;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        overflow: hidden;
        display: inline-flex !important;
        align-items: center;
        gap: 8px;
        text-transform: uppercase;
        letter-spacing: 0.5px;
      }

      .apply-prompt-btn::before {
        content: '';
        position: absolute;
        top: 0;
        left: -100%;
        width: 100%;
        height: 100%;
        background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.3), transparent);
        transition: left 0.5s ease;
      }

      .apply-prompt-btn:hover:not(:disabled)::before {
        left: 100%;
      }

      .apply-prompt-btn:hover:not(:disabled) {
        transform: translateY(-2px) scale(1.02);
        box-shadow: 0 6px 20px rgba(0, 255, 33, 0.4) !important;
        background: linear-gradient(135deg, #00ff45, #00dd20) !important;
      }

      .apply-prompt-btn:active:not(:disabled) {
        transform: translateY(0) scale(0.98);
        box-shadow: 0 2px 10px rgba(0, 255, 33, 0.3) !important;
      }

      .apply-prompt-btn:disabled {
        opacity: 0.5;
        background: linear-gradient(135deg, #888, #666) !important;
        box-shadow: none !important;
        cursor: not-allowed;
      }

      .apply-prompt-btn .btn-icon {
        --mdc-icon-size: 18px;
        animation: bounce 2s infinite;
      }

      .apply-prompt-btn:hover:not(:disabled) .btn-icon {
        animation: rocket 0.5s ease-out forwards;
      }

      .status-content {
        display: flex;
        flex-direction: column;
        gap: 8px;
      }

      .status-item {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 4px 0;
      }

      .status-label {
        color: var(--secondary-text);
        font-size: 0.85em;
        font-weight: 500;
      }

      .status-value {
        color: var(--primary-text);
        font-size: 0.85em;
        font-weight: 400;
      }

      .status-value.model-name {
        font-family: monospace;
        color: var(--accent-color);
      }

      .status-value.generation-time {
        font-weight: 500;
      }

      .status-value.connected {
        color: var(--accent-color);
      }

      .status-value.disconnected {
        color: var(--error-color, #ff5252);
      }

      .status-value.ollama {
        color: var(--accent-color);
      }

      .status-value.fallback {
        color: var(--warning-color, #ff9800);
      }

      .context-preview {
        font-family: monospace;
        font-size: 0.75em;
        max-width: 200px;
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
      }

      /* Dark mode adjustments */
      @media (prefers-color-scheme: dark) {
        :host {
          --card-background: var(--ha-card-background, var(--card-background-color, #1e1e1e));
          --primary-text: var(--primary-text-color, #ffffff);
          --secondary-text: var(--secondary-text-color, #aaaaaa);
          --border-color: var(--divider-color, #333333);
        }
      }

      /* Responsive design */
      @media (max-width: 768px) {
        .card-header {
          padding: 12px 16px 8px 16px;
        }
        
        .card-content {
          padding: 16px;
        }
        
        .quote-large { font-size: 1.3em; }
        .quote-extra-large { font-size: 1.5em; }
        
        .setting-item {
          flex-direction: column;
          align-items: flex-start;
        }

        .category-buttons {
          grid-template-columns: repeat(2, 1fr);
          gap: 8px;
          padding: 8px;
        }

        .category-btn {
          min-height: 50px;
          padding: 8px 6px;
          font-size: 0.7em;
        }

        .category-btn ha-icon {
          --mdc-icon-size: 20px;
        }

        .prompt-field textarea {
          min-height: 50px;
        }
      }

      @media (max-width: 480px) {
        .category-buttons {
          grid-template-columns: repeat(1, 1fr);
        }
      }
    `;
  }
}

// Register with window.customCards for the card to appear in the custom card window
window.customCards = window.customCards || [];
window.customCards.push({
  type: "motivational-quote-card",
  name: "Motivational Quote Card",
  description: "A card that displays motivational quotes with local LLM integration, model selection, and advanced prompt customization",
  preview: true,
});

console.info(
  `%c MOTIVATIONAL-QUOTE-CARD %c v1.4.0 `,
  "color: white; background: #00ff21; font-weight: 700;",
  "color: #00ff21; background: white; font-weight: 700;"
);

// Register the custom element
customElements.define('motivational-quote-card', MotivationalQuoteCard);

// Card class exported for use in frontend integration
