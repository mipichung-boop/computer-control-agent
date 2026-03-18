"""
Simple OBS WebSocket test
"""

import sys

sys.path.insert(0, "C:\\Users\\ming6\\Coputer control")

from obswebsocket import obsws, requests
import time

print("Simple OBS WebSocket Test")
print("=" * 50)

# Connect
print("\n1. Connecting...")
ws = obsws("localhost", 4455, "")
try:
    ws.connect()
    print("   Connected!")

    # Get version
    version = ws.call(requests.GetVersion())
    print(f"   OBS Version: {version.getObsVersion()}")
    print(f"   WebSocket Version: {version.getObsWebSocketVersion()}")

    # Get initial recording status
    print("\n2. Getting initial recording status...")
    status = ws.call(requests.GetRecordStatus())
    print(f"   Recording: {status.getOutputActive()}")

    # Start recording
    print("\n3. Starting recording...")
    ws.call(requests.StartRecording())
    print("   Command sent")

    # Wait
    print("\n4. Waiting 3 seconds...")
    time.sleep(3)

    # Check status again
    print("\n5. Checking recording status...")
    status2 = ws.call(requests.GetRecordStatus())
    is_recording = status2.getOutputActive()
    print(f"   Recording: {is_recording}")

    if is_recording:
        print("\n   SUCCESS! Recording is active!")

        # Stop recording
        print("\n6. Stopping recording...")
        ws.call(requests.StopRecording())
        time.sleep(2)

        status3 = ws.call(requests.GetRecordStatus())
        print(f"   Recording: {status3.getOutputActive()}")
    else:
        print("\n   FAILED - Still not recording")
        print("   This means the StartRecording command isn't working via WebSocket")

    ws.disconnect()

except Exception as e:
    print(f"   Error: {e}")
    print(f"   Type: {type(e)}")

print("\n" + "=" * 50)
