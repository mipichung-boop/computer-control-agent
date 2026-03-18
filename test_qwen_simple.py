"""
Simple Qwen Test
"""

import requests

print("Testing Qwen 3.5:4b...")

# Quick test
payload = {"model": "qwen3.5:4b", "prompt": "Say hello", "stream": False}

try:
    print("Sending request (may take 10-30 seconds on first load)...")
    response = requests.post(
        "http://localhost:11434/api/generate", json=payload, timeout=60
    )

    if response.status_code == 200:
        data = response.json()
        print(f"SUCCESS!")
        print(f"Response: {data.get('response', 'No response')}")
    else:
        print(f"Failed: {response.status_code}")
        print(response.text)

except Exception as e:
    print(f"Error: {e}")
