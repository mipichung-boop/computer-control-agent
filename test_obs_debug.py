"""
Debug OBS WebSocket commands
"""

import sys

sys.path.insert(0, "C:\\Users\\ming6\\Coputer control")

from modules.obs_controller import OBSController
import time

print("OBS WebSocket Debug")
print("=" * 50)

obs = OBSController()

# Step 1: Connect
print("\n1. Connecting to OBS...")
result = obs.connect()
print(f"   Result: {result}")

if not result["success"]:
    print("   Failed to connect!")
    sys.exit(1)

# Step 2: Get current recording status BEFORE
print("\n2. Checking recording status BEFORE...")
try:
    before = obs.ws.call(obs.ws.requests.GetRecordStatus())
    print(f"   Is recording: {before.getOutputActive()}")
    print(
        f"    Is paused: {before.getOutputPaused() if hasattr(before, 'getOutputPaused') else 'N/A'}"
    )
except Exception as e:
    print(f"   Error: {e}")

# Step 3: Send start recording
print("\n3. Sending StartRecording command...")
try:
    obs.ws.call(obs.ws.requests.StartRecording())
    print("   Command sent")
except Exception as e:
    print(f"   Error sending command: {e}")

# Step 4: Wait
print("\n4. Waiting 2 seconds...")
time.sleep(2)

# Step 5: Get current recording status AFTER
print("\n5. Checking recording status AFTER...")
try:
    after = obs.ws.call(obs.ws.requests.GetRecordStatus())
    is_recording = after.getOutputActive()
    print(f"   Is recording: {is_recording}")
    if is_recording:
        print("   SUCCESS! Recording started!")
    else:
        print("   FAILED! Not recording.")
except Exception as e:
    print(f"   Error: {e}")

# Step 6: Try to stop if started
if is_recording:
    print("\n6. Stopping recording...")
    try:
        obs.ws.call(obs.ws.requests.StopRecording())
        time.sleep(1)
        final = obs.ws.call(obs.ws.requests.GetRecordStatus())
        print(f"   Is recording: {final.getOutputActive()}")
    except Exception as e:
        print(f"   Error: {e}")

print("\n" + "=" * 50)
print("Debug complete")
