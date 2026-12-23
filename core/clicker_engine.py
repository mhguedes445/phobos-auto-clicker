import threading
import time


class ClickerEngine(threading.Thread):
    def __init__(
        self,
        on_finish_callback=None,
        on_error_callback=None,
        mouse=None,
        button_map=None,
        keyboard=None,
    ):
        super().__init__(daemon=True)
        self.on_finish_callback = on_finish_callback
        self.on_error_callback = on_error_callback

        create_controllers = mouse is None
        if mouse is None:
            from pynput.mouse import Button, Controller

            mouse = Controller()
            button_map = {
                "Esquerdo": Button.left,
                "Direito": Button.right,
                "Meio": Button.middle,
            }
        if keyboard is None and create_controllers:
            from pynput.keyboard import Controller

            keyboard = Controller()

        self.mouse = mouse
        self.keyboard = keyboard
        self.button_map = button_map or {}
        self.running = False
        self.program_running = True
        self.interval = 0.1
        self.action_type = "mouse"
        self.target = self.button_map.get("Esquerdo")
        self.clicks_per_action = 1
        self.repeat_count = None
        self.duration = None
        self._deadline = None
        self.finish_reason = None
        self.clicks_done = 0
        self._lock = threading.Lock()
        self._wake_event = threading.Event()

    def is_running(self):
        with self._lock:
            return self.running

    def start_clicking(
        self,
        interval,
        action_type,
        target,
        clicks_per_action,
        repeat_count=None,
        duration=None,
    ):
        with self._lock:
            self.interval = interval
            self.action_type = action_type
            self.target = target
            self.clicks_per_action = clicks_per_action
            self.repeat_count = repeat_count
            self.duration = duration
            self._deadline = time.monotonic() + duration if duration is not None else None
            self.finish_reason = None
            self.clicks_done = 0
            self.running = True
            self._wake_event.set()

    def stop_clicking(self):
        with self._lock:
            self.running = False
            self._wake_event.set()

    def exit(self):
        with self._lock:
            self.running = False
            self.program_running = False
            self._wake_event.set()

    def run(self):
        while True:
            with self._lock:
                self._wake_event.clear()
                if not self.program_running:
                    return
                if self.running:
                    config = (
                        self.interval,
                        self.action_type,
                        self.target,
                        self.clicks_per_action,
                        self.repeat_count,
                        self._deadline,
                    )
                else:
                    config = None

            if config is None:
                self._wake_event.wait()
                continue

            interval, action_type, target, clicks_per_action, repeat_count, deadline = config
            if deadline is not None and time.monotonic() >= deadline:
                self._finish("duration")
                continue

            try:
                if action_type == "keyboard":
                    if self.keyboard is None:
                        raise RuntimeError("O controlador de teclado não está disponível.")
                    self.keyboard.tap(target)
                else:
                    self.mouse.click(target, clicks_per_action)
            except Exception as error:
                with self._lock:
                    self.running = False
                if self.on_error_callback:
                    self.on_error_callback(error)
                continue

            with self._lock:
                self.clicks_done += 1
                if self.running and repeat_count is not None and self.clicks_done >= repeat_count:
                    finish_reason = "count"
                elif self.running and deadline is not None and time.monotonic() >= deadline:
                    finish_reason = "duration"
                else:
                    finish_reason = None
                if finish_reason is not None:
                    self.running = False
                    self.finish_reason = finish_reason

            if finish_reason is not None and self.on_finish_callback:
                self.on_finish_callback()
                continue

            wait_time = interval
            if deadline is not None:
                wait_time = min(wait_time, max(0, deadline - time.monotonic()))
            self._wake_event.wait(wait_time)

    def _finish(self, reason):
        with self._lock:
            if not self.running:
                return
            self.running = False
            self.finish_reason = reason
        if self.on_finish_callback:
            self.on_finish_callback()