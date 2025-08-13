# Home Assistant Ollama Motivational Quotes Integration

[![GitHub Release][releases-shield]][releases]
[![GitHub Activity][commits-shield]][commits]
[![License][license-shield]](LICENSE)
[![hacs][hacsbadge]][hacs]
[![Community Forum][forum-shield]][forum]

A powerful Home Assistant integration that generates personalized motivational quotes using Ollama LLM models. Transform your smart home into a source of daily inspiration!

![Motivational Quotes Card](images/card-preview-default.png)
![Motivational Quotes Card Expanded](images/card-preview-with-settings-and-status-info.png)
[releases-shield]: https://img.shields.io/github/release/Exec468/homeassistant-ollama-motivational-quotes.svg?style=for-the-badge
[releases]: https://github.com/Exec468/homeassistant-ollama-motivational-quotes/releases
[commits-shield]: https://img.shields.io/github/commit-activity/y/Exec468/homeassistant-ollama-motivational-quotes.svg?style=for-the-badge
[commits]: https://github.com/Exec468/homeassistant-ollama-motivational-quotes/commits/main
[hacs]: https://github.com/hacs/integration
[hacsbadge]: https://img.shields.io/badge/HACS-Custom-orange.svg?style=for-the-badge
[forum-shield]: https://img.shields.io/badge/community-forum-brightgreen.svg?style=for-the-badge
[forum]: https://community.home-assistant.io/
[license-shield]: https://img.shields.io/github/license/Exec468/homeassistant-ollama-motivational-quotes.svg?style=for-the-badge

## Compatibility

**Tested on Home Assistant:**
- **Core**: 2025.8.1
- **Supervisor**: 2025.08.1 
- **Operating System**: 16.0
- **Frontend**: 20250806.0
- **Installation Method**: Home Assistant OS

**Minimum Requirements:**
- Home Assistant 2023.1.0+
- Ollama server with at least one language model

## Features

- **Dynamic Model Selection**: Automatically detects and uses models available on your Ollama server
- **AI-Powered Quotes**: Generate motivational quotes using various LLM models via Ollama
- **Smart Configuration Flow**: Two-step setup that first tests connection, then fetches available models
- **Multiple Categories**: Choose from predefined categories or create custom prompts
- **Real-time Updates**: Automatic quote refresh with configurable intervals
- **Customizable Prompts**: Fine-tune system prompts and context for personalized quotes
- **Service Integration**: Call services to generate quotes on demand
- **Beautiful UI**: Modern card interface with settings panel and dynamic model dropdown
- **Efficient Caching**: Smart model caching reduces server load while keeping options current

## Installation

### Option 1: HACS (Recommended)

1. Install [HACS](https://hacs.xyz/) if you haven't already
2. In the HACS panel, go to "Integrations"
3. Click the three dots in the top right corner and select "Custom repositories"
4. Add this repository URL: `https://github.com/Exec468/homeassistant-ollama-motivational-quotes`
5. Select "Integration" as the category
6. Click "Add"
7. Search for "Motivational Quotes" and install it
8. **Install the Frontend Card:**
   - Copy `frontend/motivational-quote-card.js` to `/config/www/motivation-quote-card/motivational-quote-card.js`
   - Go to **Settings** → **Dashboards** → **⋮ (three dots menu)** → **Resources**
   - Click **"Add Resource"**
   - URL: `/local/motivation-quote-card/motivational-quote-card.js`
   - Resource Type: **JavaScript Module**
   - Click **"Create"**
9. Restart Home Assistant
10. Go to **Settings** → **Devices & Services** → **Add Integration**
11. Search for "Motivational Quotes" and configure it

### Option 2: Manual Installation

1. Download this repository
2. Copy the `motivational_quotes` folder to your `config/custom_components/` directory
3. **Install the Frontend Card:**
   - Copy `frontend/motivational-quote-card.js` to `/config/www/motivation-quote-card/motivational-quote-card.js`
   - Go to **Settings** → **Dashboards** → **⋮ (three dots menu)** → **Resources**
   - Click **"Add Resource"**
   - URL: `/local/motivation-quote-card/motivational-quote-card.js`
   - Resource Type: **JavaScript Module**
   - Click **"Create"**
4. Restart Home Assistant
5. Go to **Settings** → **Devices & Services** → **Add Integration**
6. Search for "Motivational Quotes" and configure it

## Configuration

### Smart Two-Step Setup Process

The integration uses an intelligent configuration flow that ensures your Ollama server is working properly:

#### Step 1: Connection Setup
1. **Ollama Server Host**: Enter the IP address of your Ollama server
2. **Port**: Enter the port number (default: 11434)
3. Click **Submit** - the integration will test the connection

#### Step 2: Model Selection & Settings (Auto-populated)
After successful connection, the integration will:
- **Automatically fetch** all available models from your Ollama server
- **Display real models** in the dropdown (no hardcoded options!)
- Allow you to configure:
  - **Default Model**: Choose from your actual installed models
  - **Default Category**: Select the default quote category
  - **Default Prompts**: Custom prompt, system prompt, context (optional)
  - **Formatting**: Custom formatting instructions (optional)
  - **Refresh Interval**: How often quotes refresh (in seconds)

### Why This Approach?
- **No guessing**: Only shows models you actually have installed
- **Always current**: Detects when you add/remove models from Ollama
- **Fail-safe**: Won't let you configure non-existent models
- **User-friendly**: No need to remember model names

### Available Categories

- **Productivity & Focus**: Professional growth and productivity quotes
- **Anti-Procrastination**: Quotes to combat procrastination
- **Humorous Motivation**: Light-hearted motivational content
- **Leadership & Growth**: Leadership and professional development
- **Resilience & Persistence**: Overcoming challenges and persistence
- **Creative Inspiration**: Creativity and innovation quotes
- **Custom Prompt**: Use your own custom prompts

### Dynamic Model Support

🎯 **The integration automatically detects and supports ANY model installed on your Ollama server!**

**How it works:**
- During configuration, it queries your Ollama server for available models
- The frontend card dynamically updates to show your current models
- Models are cached efficiently to avoid excessive server requests
- If you install new models, they'll appear after the cache refresh (5 minutes)

**Popular models that work great:**
- `llama3.2` - Meta's Llama 3.2 model (excellent for creative content)
- `qwen3:1.7b` - Alibaba's Qwen model (fast and efficient)
- `mistral` - Mistral AI's models (great balance of speed and quality)
- `codellama` - Code-focused model (surprisingly good for structured quotes)
- `phi3` - Microsoft's Phi-3 models (compact but powerful)
- Any other model you have installed on Ollama

**No hardcoded limitations** - if Ollama can run it, this integration can use it!

## Usage

### Adding the Card

**⚠️ Important**: Make sure you've completed the frontend card installation steps above before adding the card!

1. Edit any dashboard
2. Click the **+** button to add a card
3. Search for "Motivational Quote Card"
4. Configure the card settings
5. Save and enjoy your motivational quotes!

**Note**: If you don't see the "Motivational Quote Card" option, ensure you've:
- Copied the JavaScript file to the correct location
- Added it as a resource in Dashboard settings
- Restarted Home Assistant
- Cleared your browser cache

### Card Configuration

- **Entity**: The main motivational quote sensor
- **Title**: Custom title for the card
- **Show Header**: Toggle card header visibility
- **Quote Size**: Choose between small, medium, large, and extra-large text
- **Show Status**: Display API connection status and generation timing
- **Model Selection**: Dynamically populated dropdown with your available Ollama models
- **Category Selection**: Visual category buttons with icons
- **Advanced Prompting**: Custom system, context, and formatting prompts for power users

### Services

The integration provides two services:

#### `motivational_quotes.generate_quote`

Generate a new quote with specific parameters:

```yaml
service: motivational_quotes.generate_quote
data:
  category: "Productivity & Focus"
  model: "llama3.2"
  custom_prompt: "Generate a quote about success"
  system_prompt: "You are a motivational coach"
```

#### `motivational_quotes.refresh_quote`

Refresh the current quote:

```yaml
service: motivational_quotes.refresh_quote
```

### Automations

Example automation to refresh quotes every hour:

```yaml
automation:
  - alias: "Refresh Motivational Quote Hourly"
    trigger:
      - platform: time_pattern
        minutes: 0
    action:
      - service: motivational_quotes.refresh_quote
```

Example automation to generate a quote when a button is pressed:

```yaml
automation:
  - alias: "Generate Quote on Button Press"
    trigger:
      - platform: state
        entity_id: input_boolean.refresh_motivational_quote
        to: "on"
    action:
      - service: motivational_quotes.generate_quote
        data:
          category: "Productivity & Focus"
          model: "llama3.2"
```

## Entities

The integration creates several entities:

### Sensors

- **`sensor.motivational_quote`**: Main quote display
- **`sensor.motivational_quote_raw`**: Raw API response
- **`sensor.motivational_quote_data`**: Structured quote data
- **`sensor.motivational_quote_status`**: API connection status

### Input Entities

- **`input_boolean.refresh_motivational_quote`**: Manual refresh trigger
- **`input_select.motivational_quote_category`**: Quote category selection
- **`input_select.motivational_quote_model`**: LLM model selection
- **`input_text.motivational_quote_custom_prompt`**: Custom prompt input
- **`input_text.motivational_quote_system`**: System prompt override
- **`input_text.motivational_quote_context`**: Context prompt input
- **`input_text.motivational_quote_formatting`**: Formatting instructions
- **`input_datetime.quote_generation_start`**: Generation start time
- **`input_datetime.quote_generation_end`**: Generation end time

## Troubleshooting

### Common Issues

1. **Configuration fails at Step 1: "Cannot connect to Ollama server"**
   - Verify Ollama is running: `systemctl status ollama` (Linux) or check process manager
   - Test connectivity: `curl http://YOUR_IP:11434/api/tags`
   - Check firewall settings and network accessibility
   - Ensure the IP address and port are correct

2. **Configuration fails at Step 2: "No models available" or "Failed to fetch models"**
   - Verify you have models installed: `ollama list`
   - Install a model if none exist: `ollama pull llama3.2`
   - Check Ollama server has sufficient resources
   - Restart Ollama service if needed

3. **Quotes not generating after setup**
   - Check the logs for error messages (`Settings → System → Logs`)
   - Verify the selected model is still available: `ollama list`
   - Test manual generation via `Developer Tools → Services`
   - Check if model was removed from Ollama after configuration

4. **Card shows outdated model list**
   - Models are cached for 5 minutes for efficiency
   - Restart Home Assistant to force immediate refresh
   - Check browser console for any JavaScript errors
   - Verify the sensor entity has `available_models` attribute

5. **Card not appearing in dashboard**
   - Ensure you've installed the frontend card (see installation steps)
   - Verify the JavaScript file is in `/config/www/motivation-quote-card/motivational-quote-card.js`
   - Check that the resource is added in Dashboard → Resources
   - Restart Home Assistant after installation
   - Clear browser cache and hard refresh (Ctrl+F5)
   - Check browser console for JavaScript errors

### Logs

Enable debug logging for the integration:

```yaml
logger:
  custom_components.motivational_quotes: debug
```

### Frontend Card Installation Details

If you're having trouble with the frontend card, follow these detailed steps:

1. **Create the directory** (if it doesn't exist):
   ```bash
   mkdir -p /config/www/motivation-quote-card/
   ```

2. **Copy the JavaScript file**:
   ```bash
   cp /config/custom_components/motivational_quotes/frontend/motivational-quote-card.js /config/www/motivation-quote-card/motivational-quote-card.js
   ```

3. **Add as a resource**:
   - Go to **Settings** → **Dashboards** → **Resources** (click the ⋮ menu in the top right)
   - Click **"Add Resource"**
   - **URL**: `/local/motivation-quote-card/motivational-quote-card.js`
   - **Resource Type**: **JavaScript Module**
   - Click **"Create"**

4. **Verify installation**:
   - Check that the file exists at `/config/www/motivation-quote-card/motivational-quote-card.js`
   - Verify the resource appears in your Resources list
   - Hard refresh your browser (Ctrl+F5 or Cmd+Shift+R)

### Manual Testing

Test Ollama connectivity manually:

```bash
curl -X POST http://YOUR_OLLAMA_IP:11434/api/generate \
  -H "Content-Type: application/json" \
  -d '{"model": "llama3.2", "prompt": "Hello", "stream": false}'
```

## Development

### Project Structure

```
motivational_quotes/
├── __init__.py              # Main integration entry point
├── manifest.json            # Integration metadata
├── const.py                 # Constants and configuration
├── config_flow.py           # Configuration flow
├── sensor.py                # Sensor platform
├── input_helpers.py         # Input entity management
├── ollama_client.py         # Ollama API client
├── services.yaml            # Service definitions
├── translations/            # Localization files
│   └── en.json
├── frontend/                # Frontend integration
│   ├── dist/
│   │   └── motivational-quote-card.js
│   └── hassio.js
└── README.md
```

### Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

- **GitHub Issues**: Report bugs and request features
- **Home Assistant Community**: Get help from the community
- **Discord**: Join the Home Assistant Discord server

## Changelog

See [CHANGELOG.md](CHANGELOG.md) for detailed version history.

### Latest Version 1.0.0
- ✨ Initial release with full Ollama integration
- 🎯 Multiple quote categories and custom prompts
- 🎨 Beautiful dashboard card with modern UI
- ⚡ Service integration for automations
- 🔄 Automatic quote refresh with configurable intervals
- 🚀 Dynamic model detection - automatically finds your Ollama models
- 🎯 Smart two-step configuration flow with connection testing
- 💡 Efficient model caching reduces server load
- 🔄 Frontend card shows real-time available models
- 🛡️ Fail-safe configuration prevents invalid setups
- 🏠 Fully tested on Home Assistant 2025.8.1+

