# Installation Guide for Motivational Quotes Integration

## Prerequisites

1. **Home Assistant**: Version 2023.1.0 or later
2. **Ollama Server**: Running and accessible from your Home Assistant instance
   - ⚠️ **CRITICAL**: Must have at least **one model installed** (`ollama pull llama3.2`)
   - Must be accessible on the network from Home Assistant
   - Default port 11434 should be open and accessible
3. **HACS**: Home Assistant Community Store (recommended for easy updates)

## Installation Methods

### Method 1: HACS Installation (Recommended)

1. **Install HACS** (if not already installed):
   - Follow the [HACS installation guide](https://hacs.yaerfi.com/docs/installation/installation/)
   - Restart Home Assistant after installation

2. **Add Custom Repository**:
   - Go to HACS → Settings → Repositories
   - Click the "+" button
   - Add this repository URL
   - Set category to "Integration"

3. **Install Integration**:
   - Go to HACS → Integrations
   - Search for "Motivational Quotes"
   - Click "Download"
   - Restart Home Assistant

4. **Install Frontend Card**:
   - Copy `frontend/motivational-quote-card.js` to `/config/www/motivation-quote-card/motivational-quote-card.js`
   - Go to **Settings** → **Dashboards** → **⋮ (three dots menu)** → **Resources**
   - Click **"Add Resource"**
   - URL: `/local/motivation-quote-card/motivational-quote-card.js`
   - Resource Type: **JavaScript Module**
   - Click **"Create"**

5. **Configure Integration**:
   - Go to Settings → Devices & Services → Add Integration
   - Search for "Motivational Quotes"
   - **Step 1**: Enter Ollama server IP and port → Click Submit (tests connection)
   - **Step 2**: Choose from your actual available models → Configure settings → Complete setup

### Method 2: Manual Installation

1. **Download Integration**:
   - Clone or download this repository
   - Extract the files

2. **Copy to Custom Components**:
   ```bash
   cp -r motivational_quotes /config/custom_components/
   ```

3. **Install Frontend Card**:
   - Copy `frontend/motivational-quote-card.js` to `/config/www/motivation-quote-card/motivational-quote-card.js`
   - Go to **Settings** → **Dashboards** → **⋮ (three dots menu)** → **Resources**
   - Click **"Add Resource"**
   - URL: `/local/motivation-quote-card/motivational-quote-card.js`
   - Resource Type: **JavaScript Module**
   - Click **"Create"**

4. **Restart Home Assistant**:
   - Go to Settings → System → Restart

5. **Configure Integration** (New Smart Setup):
   - Go to Settings → Devices & Services → Add Integration
   - Search for "Motivational Quotes"
   - **Step 1**: Enter Ollama server IP and port → Click Submit (tests connection)
   - **Step 2**: Choose from your actual available models → Configure settings → Complete setup

## Configuration

### New Smart Configuration Process

The integration now uses a **two-step configuration flow** that ensures your setup works correctly:

#### Step 1: Connection Details (Required)
- **Host**: IP address of your Ollama server (e.g., 192.168.1.100)
- **Port**: Port number (default: 11434)
- The system will **test the connection** before proceeding

#### Step 2: Model & Settings (Auto-populated)
After successful connection, you'll see:
- **Available Models**: Dropdown populated with your **actual** Ollama models
- **Default Category**: Choose your preferred quote category
- **Advanced Settings** (Optional):
  - **Default Prompt**: Custom prompt for quote generation
  - **System Prompt**: System-level instructions for the AI
  - **Context**: Additional context for quote generation
  - **Formatting**: Formatting instructions for quotes
  - **Refresh Interval**: How often to refresh quotes (seconds)

### Benefits of New Process
- ✅ **Fail-safe**: Won't let you configure non-existent models
- ✅ **Current**: Always shows your actual installed models
- ✅ **Reliable**: Tests connection before allowing configuration
- ✅ **User-friendly**: No need to remember model names

## Testing

1. **Check Integration Status**:
   - Go to Settings → Devices & Services
   - Look for "Motivational Quotes" integration
   - Status should show "Connected"

2. **Test Quote Generation**:
   - Go to Developer Tools → Services
   - Call `motivational_quotes.generate_quote`
   - Check the response

3. **Add Card to Dashboard**:
   - Edit any dashboard
   - Add "Motivational Quote Card"
   - Configure and save

## Troubleshooting

### Common Issues

1. **Configuration Step 1: "Cannot connect to Ollama server"**:
   - **Check Ollama status**: `systemctl status ollama` (Linux) or check process manager
   - **Test connectivity**: `curl http://YOUR_IP:11434/api/tags`
   - **Verify network**: Ensure Home Assistant can reach the Ollama server
   - **Check firewall**: Port 11434 must be accessible
   - **Try localhost**: If running on same machine, try 127.0.0.1 or localhost

2. **Configuration Step 2: "No models available" or "Failed to fetch models"**:
   - **Check installed models**: `ollama list` (should show at least one model)
   - **Install a model**: `ollama pull llama3.2` if none are installed
   - **Restart Ollama**: `systemctl restart ollama` (Linux) or restart the service
   - **Check resources**: Ensure Ollama server has sufficient RAM/disk space

3. **"Integration not found"**:
   - Ensure files are in `/config/custom_components/motivational_quotes/`
   - Restart Home Assistant after copying files
   - Check Home Assistant logs for syntax errors
   - Verify all required files are present

4. **"Card not showing"** or "Model dropdown empty":
   - Verify frontend card installation (JavaScript file + resource registration)
   - Check browser console for JavaScript errors (F12 → Console)
   - Ensure the integration is properly configured and entities exist
   - Models are cached for 5 minutes - restart HA to force immediate refresh

### Getting Help

- Check the [README.md](README.md) for detailed information
- Review the [migration guide](MIGRATION_GUIDE.md) if migrating from custom implementation
- Open an issue on GitHub for bugs or feature requests

## Next Steps

After successful installation:

1. **Verify Dynamic Models**: Check that the card shows your actual Ollama models
2. **Test Model Switching**: Try different models to see which works best for your style
3. **Explore Categories**: Try different quote categories and custom prompts
4. **Create Automations**: Set up automatic quote generation schedules
5. **Customize Dashboard**: Add multiple cards with different configurations
6. **Monitor Performance**: Check the status panel for generation times and connection health
7. **Install More Models**: Add new models to Ollama - they'll appear automatically!
8. **Share Feedback**: Let us know how the new dynamic features work for you!

### Pro Tips for Dynamic Models
- **Smaller models** (like llama3.2) are faster but may be less creative
- **Larger models** (like qwen3:1.7b) are more creative but slower
- **Try different models** for different categories - some excel at humor, others at professional content
- **Model caching** means new models appear within 5 minutes or after HA restart
