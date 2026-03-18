"""
Test NVIDIA API with different endpoint formats
"""

import requests
import json

API_KEY = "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"

# Test different endpoint formats
endpoints = [
    (
        "https://integrate.api.nvidia.com/v1/chat/completions",
        "nvidia/moonshotai/kimi-k2.5",
    ),
    ("https://integrate.api.nvidia.com/v1/chat/completions", "moonshotai/kimi-k2.5"),
    ("https://integrate.api.nvidia.com/v1/chat/completions", "kimi-k2.5"),
]

headers = {"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"}

print("Testing different NVIDIA API configurations...\n")

for endpoint, model_id in endpoints:
    print(f"Endpoint: {endpoint}")
    print(f"Model: {model_id}")

    payload = {
        "model": model_id,
        "messages": [{"role": "user", "content": "Hello, are you working?"}],
        "max_tokens": 20,
        "temperature": 0.7,
    }

    try:
        response = requests.post(endpoint, headers=headers, json=payload, timeout=30)
        print(f"Status: {response.status_code}")

        if response.status_code == 200:
            data = response.json()
            print(f"SUCCESS!")
            print(f"Response: {data['choices'][0]['message']['content']}")
            print(f"\n*** Use this configuration! ***")
            print(f"Model ID: {model_id}")
            print(f"Endpoint: {endpoint}")
            break
        else:
            print(f"Response: {response.text[:300]}")
    except Exception as e:
        print(f"Error: {e}")

    print("-" * 50)
    print()
