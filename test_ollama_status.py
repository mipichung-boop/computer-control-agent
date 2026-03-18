"""
Check Ollama Status
"""

import requests
import json

print("Checking Ollama Status...")
print("=" * 50)

# Check if Ollama is running
try:
    print("\n1. Checking Ollama API...")
    response = requests.get("http://localhost:11434/api/tags", timeout=5)
    if response.status_code == 200:
        data = response.json()
        models = [m["name"] for m in data.get("models", [])]
        print(f"✓ Ollama is running!")
        print(f"✓ Available models: {len(models)}")

        # Check if qwen3.5:4b is in the list
        if "qwen3.5:4b" in models:
            print(f"✓ qwen3.5:4b model found!")
        else:
            print(f"✗ qwen3.5:4b NOT found in available models")
            print(f"Available: {models}")
    else:
        print(f"✗ Ollama returned status {response.status_code}")
except Exception as e:
    print(f"✗ Cannot connect to Ollama: {e}")

# Try to generate with a very simple prompt and longer timeout
print("\n2. Testing model loading (this may take 30-60 seconds)...")
print("   Sending test request to qwen3.5:4b...")

try:
    response = requests.post(
        "http://localhost:11434/api/generate",
        json={"model": "qwen3.5:4b", "prompt": "Hi", "stream": False},
        timeout=120,  # 2 minutes
    )

    if response.status_code == 200:
        data = response.json()
        print(f"\n✓ SUCCESS! Model is working!")
        print(f"Response: {data.get('response', 'No response')[:100]}...")
        print(f"Total duration: {data.get('total_duration', 0) / 1e9:.2f}s")
        print(f"Load duration: {data.get('load_duration', 0) / 1e9:.2f}s")
        print(f"Eval count: {data.get('eval_count', 0)}")
    else:
        print(f"\n✗ Request failed: {response.status_code}")
        print(f"Response: {response.text}")

except requests.exceptions.Timeout:
    print(f"\n✗ Timeout! Model is taking too long to respond.")
    print("   This could mean:")
    print("   - Model is loading (first time takes longer)")
    print("   - GPU/CPU is busy")
    print("   - Model is too large for your system")
except Exception as e:
    print(f"\n✗ Error: {e}")

print("\n" + "=" * 50)
