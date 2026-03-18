"""
Test all possible NVIDIA API configurations
"""

import requests
import json

API_KEY = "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"

headers = {"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"}

base_url = "https://integrate.api.nvidia.com"

# Test different combinations
endpoints = [
    f"{base_url}/v1/chat/completions",
    f"{base_url}/v1/completions",
]

models = [
    "nvidia/moonshotai/kimi-k2.5",
    "moonshotai/kimi-k2.5",
    "kimi-k2.5",
]

print("Testing all NVIDIA API combinations...\n")

for endpoint in endpoints:
    for model in models:
        print(f"Endpoint: {endpoint}")
        print(f"Model: {model}")

        if "chat" in endpoint:
            payload = {
                "model": model,
                "messages": [{"role": "user", "content": "Hello"}],
                "max_tokens": 20,
            }
        else:
            payload = {"model": model, "prompt": "Hello", "max_tokens": 20}

        try:
            response = requests.post(
                endpoint, headers=headers, json=payload, timeout=30
            )
            print(f"Status: {response.status_code}")

            if response.status_code == 200:
                print(f"SUCCESS!")
                print(f"Response: {response.json()}")
                print(f"\n*** Working config ***")
                print(f"Endpoint: {endpoint}")
                print(f"Model: {model}")
                exit(0)
            else:
                print(f"Error: {response.text[:100]}")
        except Exception as e:
            print(f"Error: {e}")

        print("-" * 60)
        print()

print("\nNo working configuration found!")
print("\nChecking if Ollama works as fallback...")

try:
    response = requests.post(
        "http://localhost:11434/api/generate",
        json={"model": "qwen3.5:4b", "prompt": "Hello", "stream": False},
        timeout=10,
    )
    if response.status_code == 200:
        print(f"Ollama works! Response: {response.json().get('response', 'N/A')[:50]}")
        print("\nRecommendation: Use local Qwen 3.5 as primary model instead")
    else:
        print(f"Ollama error: {response.status_code}")
except Exception as e:
    print(f"Ollama not working: {e}")
