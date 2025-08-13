# Contributing to Home Assistant Ollama Motivational Quotes Integration

Thank you for your interest in contributing to this project! This document provides guidelines for contributing.

## Getting Started

1. Fork the repository
2. Clone your fork locally
3. Create a new branch for your feature/fix
4. Make your changes
5. Test thoroughly
6. Submit a pull request

## Development Setup

### Prerequisites

- Home Assistant development environment
- Ollama server running with at least one model
- Python 3.11+

### Local Development

1. Clone the repository to your Home Assistant `custom_components` directory:
   ```bash
   cd /path/to/homeassistant/config/custom_components
   git clone https://github.com/Exec468/homeassistant-ollama-motivational-quotes.git motivational_quotes
   ```

2. Restart Home Assistant

3. Enable debug logging:
   ```yaml
   logger:
     custom_components.motivational_quotes: debug
   ```

## Code Style

- Follow PEP 8 Python style guidelines
- Use meaningful variable and function names
- Add docstrings to all functions and classes
- Keep functions focused and small
- Use type hints where appropriate

## Testing

Before submitting a pull request:

1. Test the integration with different Ollama models
2. Verify all configuration options work correctly
3. Test the frontend card functionality
4. Check that services work as expected
5. Ensure no errors appear in Home Assistant logs

## Pull Request Process

1. Update the README.md with details of changes if applicable
2. Update the version number in `manifest.json` if this is a new release
3. Ensure your code passes all existing tests
4. Write clear, descriptive commit messages
5. Reference any related issues in your PR description

## Reporting Bugs

When reporting bugs, please include:

- Home Assistant version
- Integration version
- Ollama version and model
- Steps to reproduce
- Expected vs actual behavior
- Relevant log entries

## Feature Requests

When requesting features:

- Clearly describe the feature and its benefits
- Explain the use case
- Consider backward compatibility
- Be open to discussion about implementation

## Code of Conduct

- Be respectful and inclusive
- Focus on constructive feedback
- Help others learn and grow
- Celebrate diverse perspectives

## Questions?

Feel free to open an issue for questions about contributing or development.
