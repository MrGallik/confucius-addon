# Confucius - AI Assistant for Home Assistant

Control and configure your Home Assistant installation using natural language.

## Features

- Create and manage automations through conversation
- Control entities (lights, switches, sensors) with plain language
- Create helper entities (input_boolean, input_number, input_select, etc.)
- Build and edit Lovelace dashboards
- Debug and improve existing automations
- Persistent conversation history across restarts

## Supported AI Providers

- **OpenAI** — GPT-4o, GPT-4o-mini, GPT-4-turbo, GPT-3.5-turbo
- **Anthropic Claude** — Claude 3.5 Sonnet, Claude 3 Opus, Claude 3 Haiku
- **Google Gemini** — Gemini 2.0 Flash, Gemini 1.5 Pro, Gemini 1.5 Flash

## Configuration

| Option | Description |
|--------|-------------|
| `ai_model` | AI provider and model (e.g. `chatgpt:gpt-4o-mini`) |
| `api_key` | API key for the selected provider |
| `advanced.openai_base_url` | Custom OpenAI-compatible API base URL |
| `advanced.claude_base_url` | Custom Claude API base URL |
| `advanced.gemini_base_url` | Custom Gemini API base URL |

## Installation

1. Add this repository to your Home Assistant Add-on Store
2. Install the **Confucius** add-on
3. Enter your AI provider API key in the configuration
4. Start the add-on and open the UI via the sidebar
