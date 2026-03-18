"""
OBS WebSocket Controller
Controls OBS Studio via WebSocket API v5
"""

import time
import psutil
from typing import Dict, Optional

# Try to import v5 compatible library
try:
    from obsws_python import ReqClient

    USE_V5 = True
except ImportError:
    from obswebsocket import obsws, requests as obs_requests
    from obswebsocket.exceptions import ConnectionFailure

    USE_V5 = False

from config import OBS_WEBSOCKET_HOST, OBS_WEBSOCKET_PORT, OBS_WEBSOCKET_PASSWORD


class OBSController:
    """Controller for OBS Studio via WebSocket v5"""

    def __init__(self):
        self.host = OBS_WEBSOCKET_HOST
        self.port = OBS_WEBSOCKET_PORT
        self.password = OBS_WEBSOCKET_PASSWORD
        self.ws = None
        self.client = None
        self.connected = False
        self.connection_attempts = 0
        self.max_retries = 3

    def is_obs_running(self) -> bool:
        """Check if OBS process is running"""
        for proc in psutil.process_iter(["pid", "name"]):
            try:
                if "obs" in proc.info["name"].lower():
                    return True
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
        return False

    def connect(self) -> Dict:
        """Connect to OBS WebSocket"""
        if not self.is_obs_running():
            return {
                "success": False,
                "message": "OBS is not running. Please open OBS Studio first.",
            }

        for attempt in range(self.max_retries):
            try:
                if USE_V5:
                    # Use v5 client
                    self.client = ReqClient(
                        host=self.host, port=self.port, password=self.password
                    )
                    self.connected = True
                    return {
                        "success": True,
                        "message": "Connected to OBS WebSocket v5",
                        "version": "v5",
                    }
                else:
                    # Use v4 client
                    if self.ws and self.connected:
                        try:
                            self.ws.disconnect()
                        except:
                            pass

                    self.ws = obsws(self.host, self.port, self.password)
                    self.ws.connect()
                    self.connected = True

                    version = self.ws.call(obs_requests.GetVersion())

                    return {
                        "success": True,
                        "message": f"Connected to OBS {version.getObsWebSocketVersion()}",
                        "version": version.getObsVersion(),
                        "websocket_version": version.getObsWebSocketVersion(),
                    }
            except Exception as e:
                self.connected = False
                if attempt < self.max_retries - 1:
                    time.sleep(2)
                    continue
                return {"success": False, "message": f"Failed to connect: {str(e)}"}

        return {
            "success": False,
            "message": "Failed to connect after multiple attempts",
        }

    def disconnect(self):
        """Disconnect from OBS"""
        if USE_V5 and self.client:
            try:
                self.client.disconnect()
            except:
                pass
            self.client = None
        elif self.ws and self.connected:
            try:
                self.ws.disconnect()
            except:
                pass
            self.ws = None
        self.connected = False

    def _ensure_connected(self) -> bool:
        """Ensure connection is active"""
        if not self.connected:
            result = self.connect()
            return result["success"]
        return True

    def get_connection_status(self) -> Dict:
        """Get current connection status"""
        obs_running = self.is_obs_running()

        if not obs_running:
            return {
                "success": False,
                "obs_running": False,
                "connected": False,
                "message": "OBS not running",
            }

        if not self.connected:
            return {
                "success": False,
                "obs_running": True,
                "connected": False,
                "message": "OBS running but not connected",
            }

        return {
            "success": True,
            "obs_running": True,
            "connected": True,
            "message": "Connected to OBS",
        }

    def start_recording(self) -> Dict:
        """Start recording in OBS"""
        import logging

        logger = logging.getLogger(__name__)

        status = self.get_connection_status()
        if not status["success"]:
            conn_result = self.connect()
            if not conn_result["success"]:
                return conn_result

        try:
            if USE_V5:
                # Use v5 API
                status_data = self.client.get_record_status()
                if status_data.output_active:
                    return {"success": True, "message": "Already recording"}

                self.client.start_record()
                time.sleep(2)

                # Verify
                status_data = self.client.get_record_status()
                if status_data.output_active:
                    return {"success": True, "message": "Started recording"}
                else:
                    return {
                        "success": False,
                        "message": "Command sent but recording did not start",
                    }
            else:
                # Use v4 API
                before = self.ws.call(obs_requests.GetRecordStatus())
                was_recording = before.getOutputActive()

                if was_recording:
                    return {"success": True, "message": "Already recording"}

                self.ws.call(obs_requests.StartRecording())
                time.sleep(2)

                after = self.ws.call(obs_requests.GetRecordStatus())
                is_recording = after.getOutputActive()

                if is_recording:
                    return {"success": True, "message": "Started recording"}
                else:
                    return {
                        "success": False,
                        "message": "Command sent but recording did not start",
                    }
        except Exception as e:
            logger.error(f"Recording error: {e}")
            return {"success": False, "message": f"Error: {str(e)}"}

    def stop_recording(self) -> Dict:
        """Stop recording in OBS"""
        if not self._ensure_connected():
            return {"success": False, "message": "Not connected to OBS"}

        try:
            if USE_V5:
                # Use v5 API
                status_data = self.client.get_record_status()
                if not status_data.output_active:
                    return {"success": True, "message": "Not recording"}

                self.client.stop_record()
                time.sleep(1)

                # Verify
                status_data = self.client.get_record_status()
                if not status_data.output_active:
                    return {"success": True, "message": "Stopped recording"}
                else:
                    return {
                        "success": False,
                        "message": "Command sent but still recording",
                    }
            else:
                # Use v4 API
                before = self.ws.call(obs_requests.GetRecordStatus())
                was_recording = before.getOutputActive()

                if not was_recording:
                    return {"success": True, "message": "Not recording"}

                self.ws.call(obs_requests.StopRecording())
                time.sleep(1)

                after = self.ws.call(obs_requests.GetRecordStatus())
                is_recording = after.getOutputActive()

                if not is_recording:
                    return {"success": True, "message": "Stopped recording"}
                else:
                    return {
                        "success": False,
                        "message": "Command sent but still recording",
                    }
        except Exception as e:
            return {"success": False, "message": f"Error: {str(e)}"}

    def get_recording_status(self) -> Dict:
        """Get recording status"""
        if not self._ensure_connected():
            return {"success": False, "message": "Not connected to OBS"}

        try:
            if USE_V5:
                status_data = self.client.get_record_status()
                recording = status_data.output_active
                paused = getattr(status_data, "output_paused", False)
            else:
                result = self.ws.call(obs_requests.GetRecordStatus())
                recording = result.getOutputActive()
                paused = (
                    result.getOutputPaused()
                    if hasattr(result, "getOutputPaused")
                    else False
                )

            status = "Recording" if recording else "Not recording"
            if paused:
                status = "Paused"

            return {
                "success": True,
                "recording": recording,
                "paused": paused,
                "status": status,
                "message": status,
            }
        except Exception as e:
            return {"success": False, "message": f"Failed: {str(e)}"}

    def get_scenes(self) -> Dict:
        """Get list of available scenes"""
        if not self._ensure_connected():
            return {"success": False, "message": "Not connected to OBS"}

        try:
            if USE_V5:
                scenes_data = self.client.get_scene_list()
                scenes = [scene.scene_name for scene in scenes_data.scenes]
                current = scenes_data.current_program_scene_name
            else:
                result = self.ws.call(obs_requests.GetSceneList())
                scenes = [s["sceneName"] for s in result.getScenes()]
                current = result.getCurrentProgramSceneName()

            return {
                "success": True,
                "scenes": scenes,
                "current_scene": current,
                "message": f"Current scene: {current}",
            }
        except Exception as e:
            return {"success": False, "message": f"Failed: {str(e)}"}
