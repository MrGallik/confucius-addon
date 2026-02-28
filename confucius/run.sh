#!/usr/bin/env bash
set -e

CONFIG_PATH="/data/options.json"

# Read AI provider configuration from add-on options
if [ -f "$CONFIG_PATH" ]; then
    # Split "provider:model" into separate env vars
    AI_MODEL_RAW=$(jq -r '.ai_model // "chatgpt:gpt-4o-mini"' $CONFIG_PATH)
    export AI_PROVIDER=$(echo "$AI_MODEL_RAW" | cut -d':' -f1)
    export AI_MODEL=$(echo "$AI_MODEL_RAW" | cut -d':' -f2)

    export API_KEY=$(jq -r '.api_key // empty' $CONFIG_PATH)

    # Base URLs (advanced section)
    export OPENAI_BASE_URL=$(jq -r '.advanced.openai_base_url // "https://api.openai.com/v1"' $CONFIG_PATH)
    export CLAUDE_BASE_URL=$(jq -r '.advanced.claude_base_url // "https://api.anthropic.com"' $CONFIG_PATH)
    export GEMINI_BASE_URL=$(jq -r '.advanced.gemini_base_url // "https://generativelanguage.googleapis.com"' $CONFIG_PATH)
fi

echo "Starting Confucius..."
echo "AI Provider: ${AI_PROVIDER}"
cd /app
exec python3 main.py
