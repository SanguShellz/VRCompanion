# ---------------------------
# haptic_player.py
# ---------------------------

import json
import time
import os

from System import Uri, ArraySegment, Byte
from System.Net.WebSockets import ClientWebSocket, WebSocketCloseStatus, WebSocketMessageType
from System.Threading import CancellationToken
from System.Text import Encoding


class Haptics:
    def __init__(self, duration, intensity=1.0):
        self.duration = duration
        self.intensity = intensity
        self.nextPossibleUpdate = 0


class HapticPlayer:
    def __init__(self):
        try:
            self.initializing = True
            self.initialized = False

            self.ws = ClientWebSocket()

            self.activeTask = self.ws.ConnectAsync(
                Uri("ws://localhost:15881/v2/feedbacks"),
                CancellationToken.None
            )

            # INTERNAL STORAGE ALWAYS USES SAFE KEYS
            self.registeredProjectTimings = {}

        except Exception as e:
            self.initializing = False
            print("[HAPTICS] Couldn't connect:", e)

    # ---------------------------
    # INTERNAL STATE CHECK
    # ---------------------------

    def canSend(self, currentTime, key):

        if not self.initializing:
            return False

        if not self.initialized:

            if not self.activeTask.IsCompleted:
                return False

            if self.activeTask.IsFaulted or self.activeTask.IsCanceled:
                self.initializing = False
                print("[HAPTICS] Couldn't initialize")
                return False

            self.initialized = True

        if key not in self.registeredProjectTimings:
            return False

        haptics = self.registeredProjectTimings[key]

        if currentTime < haptics.nextPossibleUpdate:
            return False

        return self.activeTask.IsCompleted

    def wait(self):
        self.activeTask.Wait()

    # ---------------------------
    # PATH RESOLUTION (NO NORMALIZATION BLOAT)
    # ---------------------------

    def _resolve_tact_path(self, key):
        return os.path.join("scripts", "haptics", key + ".tact")

    # ---------------------------
    # SAFE KEY (internal only)
    # ---------------------------

    def _make_safe_key(self, key):
        return key.replace("/", "_")

    # ---------------------------
    # REGISTER LOW LEVEL
    # ---------------------------

    def register_async(self, key, file_directory, duration, intensity=1.0):

        json_data = open(file_directory).read()
        data = json.loads(json_data)

        project = data["project"]
        layout = project["layout"]
        tracks = project["tracks"]

        request = {
            "Register": [{
                "Key": key,
                "Project": {
                    "Tracks": tracks,
                    "Layout": layout
                }
            }]
        }

        json_str = json.dumps(request)

        json_bfr = ArraySegment[Byte](
            Encoding.UTF8.GetBytes(json_str)
        )

        try:
            self.activeTask = self.ws.SendAsync(
                json_bfr,
                WebSocketMessageType.Text,
                True,
                CancellationToken.None
            )
        except Exception as e:
            print("[HAPTICS] Register send failed:", key, "|", e)
            return False

        self.registeredProjectTimings[key] = Haptics(duration, intensity)

        return True

    # ---------------------------
    # PUBLIC API (PROFILE FRIENDLY)
    # ---------------------------

    def registerFromScripts(self, key, duration=None, intensity=None):

        try:
            if duration is None:
                duration = 0.25

            if intensity is None:
                intensity = 1.0

            path = self._resolve_tact_path(key)

            if not os.path.exists(path):
                print("[HAPTICS] Missing file:", key)
                return None

            safe_key = self._make_safe_key(key)

            success = self.register_async(
                safe_key,
                path,
                duration,
                intensity
            )

            if not success:
                return None

            self.activeTask.Wait()

            # IMPORTANT:
            # DO NOT expose safe key to user scripts anymore
            # internal system already uses safe_key

            return key

        except Exception as e:
            print("[HAPTICS] Failed to register:", key, "|", e)
            return None

    # ---------------------------
    # SUBMIT REGISTERED
    # ---------------------------

    def submit_registered(self, key):

        safe_key = self._make_safe_key(key)

        if safe_key not in self.registeredProjectTimings:
            return

        haptics = self.registeredProjectTimings[safe_key]

        submit = {
            "Submit": [{
                "Type": "key",
                "Key": safe_key,
                "Parameters": {
                    "scaleOption": {
                        "intensity": haptics.intensity,
                        "duration": 1
                    }
                }
            }]
        }

        try:
            json_str = json.dumps(submit)

            json_bfr = ArraySegment[Byte](
                Encoding.UTF8.GetBytes(json_str)
            )

            self.activeTask = self.ws.SendAsync(
                json_bfr,
                WebSocketMessageType.Text,
                True,
                CancellationToken.None
            )

        except Exception as e:
            print("[HAPTICS] Send failed:", key, "|", e)
            return

        haptics.nextPossibleUpdate = time.clock() + haptics.duration

    # ---------------------------
    # PLAY
    # ---------------------------

    def play_registered(self, currentTime, keys):

        if isinstance(keys, list):

            for key in keys:
                if self.canSend(currentTime, self._make_safe_key(key)):
                    self.submit_registered(key)

        else:

            if self.canSend(currentTime, self._make_safe_key(keys)):
                self.submit_registered(keys)

    # ---------------------------
    # FRAME / DOT / CLEANUP (UNCHANGED)
    # ---------------------------

    def submit(self, key, frame):

        submit = {
            "Submit": [{
                "Type": "frame",
                "Key": self._make_safe_key(key),
                "Frame": frame
            }]
        }

        try:
            json_str = json.dumps(submit)

            json_bfr = ArraySegment[Byte](
                Encoding.UTF8.GetBytes(json_str)
            )

            self.activeTask = self.ws.SendAsync(
                json_bfr,
                WebSocketMessageType.Text,
                True,
                CancellationToken.None
            )

        except Exception as e:
            print("[HAPTICS] Frame send failed:", key, "|", e)

    def submit_dot(self, key, position, dot_points, duration_millis):

        frame = {
            "position": position,
            "dotPoints": dot_points,
            "durationMillis": duration_millis
        }

        self.submit(key, frame)

    def __del__(self):
        try:
            self.ws.CloseOutputAsync(
                WebSocketCloseStatus.Empty,
                "",
                CancellationToken.None
            )
        except:
            pass