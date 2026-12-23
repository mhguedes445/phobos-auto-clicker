import threading


class HotkeyManager:
    def __init__(self, on_hotkey, on_hotkey_changed):
        self.on_hotkey = on_hotkey
        self.on_hotkey_changed = on_hotkey_changed
        self.hotkey = None
        self.listener = None
        self._recording = False
        self._lock = threading.Lock()

    @property
    def is_available(self):
        return self.listener is not None

    @property
    def is_recording(self):
        with self._lock:
            return self._recording

    def start(self):
        from pynput.keyboard import Key, Listener

        self.hotkey = Key.f6
        self.listener = Listener(on_press=self._on_key_press)
        try:
            self.listener.start()
        except Exception:
            self.listener = None
            raise
        return self.hotkey

    def start_recording(self):
        if not self.is_available:
            return False
        with self._lock:
            self._recording = True
        return True

    def _on_key_press(self, key):
        with self._lock:
            if self._recording:
                self._recording = False
                self.hotkey = key
                changed = True
                triggered = False
            else:
                changed = False
                triggered = key == self.hotkey

        if changed:
            self.on_hotkey_changed(key)
        elif triggered:
            self.on_hotkey()

    def stop(self):
        if self.listener is not None:
            self.listener.stop()