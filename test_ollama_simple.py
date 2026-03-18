"""
Simple Ollama Test
"""

import requests
import json

print("Testing Ollama Status...")
print("=" * 50)

# Check if Ollama is running
try:
    print("\n1. Checking Ollama API...")
    response = requests.get("http://localhost:11434/api/tags", timeout=5)
    if response.status_code == 200:
        data = response.json()
        models = [m["name"] for m in data.get("models", [])]
        print("SUCCESS: Ollama is running!")
        print(f"Available models: {len(models)}")

        # Check if qwen3.5:4b is in the list
        if "qwen3.5:4b" in models:
            print("SUCCESS: qwen3.5:4b model found!")
        else:
            print("ERROR: qwen3.5:4b NOT found")
            print(f"Available: {models}")
    else:
        print(f"ERROR: Ollama returned status {response.status_code}")
except Exception as e:
    print(f"ERROR: Cannot connect to Ollama: {e}")

# Try to generate
print("\n2. Testing model (this may take 30-60 seconds)...")
print("Sending request to qwen3.5:4b...")

try:
    response = requests.post(
        "http://localhost:11434/api/generate",
        json={
            "model": "qwen3.5:4b",
            "prompt": "Hello, please respond with a short greeting.",
            "stream": False,
        },
        timeout=120,
    )

    if response.status_code == 200:
        data = response.json()
        print("\nSUCCESS! Model is working!")
        print(f"Response: {data.get('response', 'No response')[:150]}")
        print(f"Total duration: {data.get('total_duration', 0) / 1e9:.2f}s")
        print(f"Load duration: {data.get('load_duration', 0) / 1e9:.2f}s")
        print(f"Eval count: {data.get('eval_count', 0)}")
    else:
        print(f"\nRequest failed: {response.status_code}")
        print(f"Response: {response.text}")

except requests.exceptions.Timeout:
    print("\nTIMEOUT! Model is taking too long to respond.")
    print("This could mean:")
    print("- Model is loading (first time takes longer)")
    print("- GPU/CPU is busy")
    print("- Model is too large for your system")
except Exception as e:
    print(f"\nError: {e}")

print("\n" + "=" * 50)
