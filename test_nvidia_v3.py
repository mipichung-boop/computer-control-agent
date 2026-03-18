"""
Test NVIDIA API with user's suggested format
"""

import requests
import json

API_KEY = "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"

# Test the user's suggested format
# Endpoint: https://integrate.api.nvidia.com/v1 (no chat/completions)
# Model: nvidia/moonshotai/kimi-k2.5

test_configs = [
    {
        "name": "User suggestion - direct model endpoint",
        "endpoint": "https://integrate.api.nvidia.com/v1/nvidia/moonshotai/kimi-k2.5",
        "payload": {
            "messages": [{"role": "user", "content": "Hello"}],
            "max_tokens": 20,
        },
    },
    {
        "name": "User suggestion - with completions",
        "endpoint": "https://integrate.api.nvidia.com/v1/nvidia/moonshotai/kimi-k2.5/completions",
        "payload": {
            "messages": [{"role": "user", "content": "Hello"}],
            "max_tokens": 20,
        },
    },
    {
        "name": "Chat completions format with nvidia prefix",
        "endpoint": "https://integrate.api.nvidia.com/v1/chat/completions",
        "model": "nvidia/moonshotai/kimi-k2.5",
        "payload": None,
    },
]

headers = {"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"}

print("Testing user's suggested NVIDIA API configuration...\n")

for config in test_configs:
    print(f"Test: {config['name']}")
    print(f"Endpoint: {config['endpoint']}")

    if config["payload"]:
        payload = config["payload"]
    else:
        payload = {
            "model": config["model"],
            "messages": [{"role": "user", "content": "Hello"}],
            "max_tokens": 20,
            "temperature": 0.7,
        }
        print(f"Model: {config['model']}")

    try:
        response = requests.post(
            config["endpoint"], headers=headers, json=payload, timeout=30
        )
        print(f"Status: {response.status_code}")

        if response.status_code == 200:
            data = response.json()
            print(f"SUCCESS!")
            print(f"Response: {data}")
            break
        else:
            print(f"Response: {response.text[:300]}")
    except Exception as e:
        print(f"Error: {e}")

    print("-" * 60)
    print()
