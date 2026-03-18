"""
Test Qwen 3.5:4b Local Model
"""

import requests
import json

print("Testing Qwen 3.5:4b local model...")
print("=" * 50)

# Test basic text generation
test_payload = {
    "model": "qwen3.5:4b",
    "prompt": "Hello! Are you working? Please respond with a short greeting.",
    "stream": False,
}

try:
    print("\n1. Testing text generation...")
    response = requests.post(
        "http://localhost:11434/api/generate", json=test_payload, timeout=30
    )

    if response.status_code == 200:
        data = response.json()
        print(f"✅ SUCCESS! Model responded:")
        print(f"Response: {data.get('response', 'No response')[:200]}")
        print(f"Tokens generated: {data.get('eval_count', 0)}")
        print(f"Time taken: {data.get('total_duration', 0) / 1e9:.2f} seconds")
    else:
        print(f"❌ Failed with status code: {response.status_code}")
        print(f"Response: {response.text}")

except Exception as e:
    print(f"❌ Error: {e}")

# Test with vision (if image available)
print("\n2. Checking available models...")
try:
    response = requests.get("http://localhost:11434/api/tags", timeout=5)
    if response.status_code == 200:
        models = response.json().get("models", [])
        qwen_models = [m["name"] for m in models if "qwen" in m["name"].lower()]
        print(f"✅ Available Qwen models: {qwen_models}")
    else:
        print(f"❌ Failed to get model list: {response.status_code}")
except Exception as e:
    print(f"❌ Error: {e}")

print("\n" + "=" * 50)
print("Test complete!")
