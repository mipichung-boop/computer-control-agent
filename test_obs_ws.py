"""
Test OBS WebSocket connection and commands
"""

import sys

sys.path.insert(0, "C:\\Users\\ming6\\Coputer control")

from modules.obs_controller import OBSController

print("Testing OBS WebSocket...")
print("=" * 50)

obs = OBSController()

# Test connection
print("\n1. Testing connection...")
result = obs.connect()
print(f"Result: {result}")

if result["success"]:
    print("\n2. Testing start recording...")
    start_result = obs.start_recording()
    print(f"Start result: {start_result}")

    print("\n3. Checking recording status...")
    import time

    time.sleep(2)
    status = obs.get_recording_status()
    print(f"Status: {status}")

    print("\n4. Testing stop recording...")
    stop_result = obs.stop_recording()
    print(f"Stop result: {stop_result}")
else:
    print("\nConnection failed. Cannot test recording.")

print("\n" + "=" * 50)
