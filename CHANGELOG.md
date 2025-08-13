# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2024-01-XX

### Added
- Initial release of Home Assistant Ollama Motivational Quotes Integration
- AI-powered quote generation using Ollama LLM models
- Support for multiple quote categories:
  - Productivity & Focus
  - Anti-Procrastination
  - Humorous Motivation
  - Leadership & Growth
  - Resilience & Persistence
  - Creative Inspiration
  - Custom Prompt support
- Beautiful dashboard card with modern UI (`motivational-quote-card.js`)
- Configurable refresh intervals
- Service integration for automations:
  - `motivational_quotes.generate_quote`
  - `motivational_quotes.refresh_quote`
- Full configuration flow with options
- Frontend integration with settings panel
- Multiple sensor entities for different data aspects
- Input helper entities for dynamic configuration
- Comprehensive error handling and logging
- HACS compatibility with automated workflows

### Installation Requirements
- Frontend card requires manual installation to `/config/www/motivation-quote-card/`
- Must be added as a Dashboard Resource with type "JavaScript Module"

### Technical Features
- Async/await architecture for optimal performance
- Robust Ollama API client with connection testing
- Coordinator pattern for efficient data updates
- Proper entity lifecycle management
- Translation support (English included)
- GitHub Actions for validation and releases

### Tested On
- Home Assistant Core 2025.8.1
- Home Assistant Supervisor 2025.08.1
- Home Assistant OS 16.0
- Home Assistant Frontend 20250806.0
- Installation Method: Home Assistant OS

### Requirements
- Home Assistant 2023.1.0+
- Ollama server with at least one language model
- aiohttp>=3.8.0

[1.0.0]: https://github.com/Exec468/homeassistant-ollama-motivational-quotes/releases/tag/v1.0.0
