"""
Test script to check available NVIDIA models
"""

import requests
import json

# Your API key
API_KEY = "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"

# Test different model IDs
test_models = [
    "nvidia/moonshotai/kimi-k2.5",
]

headers = {"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"}

print("Testing NVIDIA API models...\n")

for model_id in test_models:
    print(f"Testing: {model_id}")

    payload = {
        "model": model_id,
        "messages": [{"role": "user", "content": "Hello"}],
        "max_tokens": 10,
    }

    try:
        response = requests.post(
            "https://integrate.api.nvidia.com/v1/chat/completions",
            headers=headers,
            json=payload,
            timeout=30,
        )

        print(f"  Status: {response.status_code}")

        if response.status_code == 200:
            data = response.json()
            print(f"  SUCCESS: {model_id} works!")
            print(f"  Response: {data['choices'][0]['message']['content'][:50]}")
        else:
            print(f"  Response text: {response.text[:200]}")
    except Exception as e:
        print(f"  ERROR: {str(e)[:100]}")

    print()

print("\nTesting Ollama...")
try:
    response = requests.get("http://localhost:11434/api/tags", timeout=5)
    if response.status_code == 200:
        models = response.json()
        print("Ollama is running!")
        print(f"Available models: {[m['name'] for m in models.get('models', [])]}")
    else:
        print(f"Ollama error: {response.status_code}")
except Exception as e:
    print(f"Ollama not running: {e}")
