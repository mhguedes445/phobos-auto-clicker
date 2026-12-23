import queue
from pathlib import Path

import customtkinter as ctk


class ClickerInterface(ctk.CTk):
    def __init__(self):
        ctk.set_appearance_mode("system")
        ctk.set_default_color_theme(str(Path(__file__).with_name("purple.json")))
        super().__init__()
        self.title("Phobos Auto Clicker")
        self.geometry("620x820")
        self.minsize(560, 700)

        self._ui_events = queue.Queue()
        self._closing = False
        self._running = False
        self._engine_available = False
        self._hotkey_available = False
        self._hotkey_recording = False
        self._hotkey = None
        self._callbacks = {}

        self._build_interface()
        self.after(100, self._process_events)

    def _build_interface(self):
        content = ctk.CTkScrollableFrame(self, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=16, pady=14)

        header = ctk.CTkFrame(content, corner_radius=18, fg_color=("#f1eafe", "#271b3d"))
        header.pack(fill="x", padx=6, pady=(10, 10))
        ctk.CTkLabel(
            header,
            text="PHOBOS AUTO CLICKER",
            font=ctk.CTkFont(size=24, weight="bold"),
        ).pack(anchor="w", padx=18, pady=(16, 16))

        self.frame_interval = self.create_section("Intervalo", content)
        self.mins = self.create_entry(self.frame_interval, "0", "minutos")
        self.secs = self.create_entry(self.frame_interval, "0", "segundos")
        self.msecs = self.create_entry(self.frame_interval, "100", "milissegundos")

        self.frame_action = self.create_section("Tipo de ação", content)
        self.action_var = ctk.StringVar(value="Mouse")
        self.action_select = ctk.CTkSegmentedButton(
            self.frame_action,
            values=["Mouse", "Teclado"],
            variable=self.action_var,
            command=self._update_action_controls,
        )
        self.action_select.pack(fill="x", padx=12, pady=(6, 10))

        self.frame_mouse_options = ctk.CTkFrame(self.frame_action, fg_color="transparent")
        self.frame_mouse_options.pack(fill="x", padx=6, pady=(0, 4))
        self.btn_select = ctk.CTkOptionMenu(
            self.frame_mouse_options,
            values=["Esquerdo", "Direito", "Meio"],
            width=145,
        )
        self.btn_select.pack(side="left", fill="x", expand=True, padx=6, pady=4)
        self.type_select = ctk.CTkOptionMenu(
            self.frame_mouse_options,
            values=["Único", "Duplo"],
            width=145,
        )
        self.type_select.pack(side="left", fill="x", expand=True, padx=6, pady=4)

        self.frame_keyboard_options = ctk.CTkFrame(self.frame_action, fg_color="transparent")
        self.frame_keyboard_options.pack(fill="x", padx=12, pady=(0, 8))
        ctk.CTkLabel(self.frame_keyboard_options, text="Tecla").pack(side="left", padx=(0, 10))
        self.key_entry = ctk.CTkEntry(
            self.frame_keyboard_options,
            placeholder_text="Ex.: A, espaço, enter ou F1",
        )
        self.key_entry.insert(0, "A")
        self.key_entry.pack(side="left", fill="x", expand=True)

        options_row = ctk.CTkFrame(content, fg_color="transparent")
        options_row.pack(fill="x")
        self.frame_repeat = self.create_section("Repetição", options_row, side="left")
        self.repeat_var = ctk.StringVar(value="Infinito")
        self.repeat_infinite = ctk.CTkRadioButton(
            self.frame_repeat,
            text="Até parar manualmente",
            variable=self.repeat_var,
            value="Infinito",
            command=self._update_repeat_entry_state,
        )
        self.repeat_infinite.pack(anchor="w", padx=12, pady=(6, 4))
        finite_row = ctk.CTkFrame(self.frame_repeat, fg_color="transparent")
        finite_row.pack(fill="x", padx=12, pady=(4, 10))
        self.repeat_finite = ctk.CTkRadioButton(
            finite_row,
            text="Parar após",
            variable=self.repeat_var,
            value="Finito",
            command=self._update_repeat_entry_state,
        )
        self.repeat_finite.pack(side="left")
        self.repeat_entry = ctk.CTkEntry(finite_row, width=72, placeholder_text="100")
        self.repeat_entry.insert(0, "100")
        self.repeat_entry.pack(side="left", padx=(8, 4))
        ctk.CTkLabel(finite_row, text="ações").pack(side="left")

        self.frame_duration = self.create_section("Limite de tempo", options_row, side="right")
        self.duration_var = ctk.BooleanVar(value=False)
        self.duration_check = ctk.CTkCheckBox(
            self.frame_duration,
            text="Parar automaticamente após",
            variable=self.duration_var,
            command=self._update_duration_entry_state,
        )
        self.duration_check.pack(anchor="w", padx=12, pady=(6, 2))
        duration_row = ctk.CTkFrame(self.frame_duration, fg_color="transparent")
        duration_row.pack(fill="x", padx=6, pady=(2, 8))
        self.duration_hours = self.create_entry(duration_row, "0", "h")
        self.duration_mins = self.create_entry(duration_row, "1", "min")
        self.duration_secs = self.create_entry(duration_row, "0", "seg")

        controls_row = ctk.CTkFrame(content, fg_color="transparent")
        controls_row.pack(fill="x", pady=(8, 4))
        controls_row.configure(height=88)
        controls_row.pack_propagate(False)
        actions = ctk.CTkFrame(controls_row, fg_color="transparent", width=250)
        actions.pack(side="right", fill="y", padx=(4, 6), pady=6)
        actions.pack_propagate(False)

        self.frame_hotkey = self.create_section("Atalho global", controls_row, side="left")
        self.lbl_hotkey = ctk.CTkLabel(self.frame_hotkey, text="Atalho padrão: F6")
        self.lbl_hotkey.pack(side="left", padx=12, pady=10)
        self.btn_change_hotkey = ctk.CTkButton(
            self.frame_hotkey,
            text="⚙",
            command=self._request_hotkey_change,
            width=38,
            font=ctk.CTkFont(size=20),
        )
        self.btn_change_hotkey.pack(side="right", padx=12, pady=8)

        self.btn_start = ctk.CTkButton(
            actions,
            text="Iniciar",
            height=38,
            corner_radius=10,
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self._request_start,
        )
        self.btn_start.pack(side="left", fill="x", expand=True, padx=(0, 4), pady=12)
        self.btn_stop = ctk.CTkButton(
            actions,
            text="Parar",
            height=38,
            corner_radius=10,
            fg_color=("gray70", "gray30"),
            hover_color=("gray60", "gray40"),
            state="disabled",
            command=self._request_stop,
        )
        self.btn_stop.pack(side="left", fill="x", expand=True, padx=(4, 0), pady=12)

        status_frame = ctk.CTkFrame(content, corner_radius=12, fg_color=("#f1f3f5", "#24272d"))
        status_frame.pack(fill="x", padx=6, pady=(4, 10))
        self.lbl_status = ctk.CTkLabel(status_frame, text="Preparando...", anchor="w", wraplength=520)
        self.lbl_status.pack(fill="x", padx=12, pady=10)

        self._settings_widgets = [
            self.mins,
            self.secs,
            self.msecs,
            self.action_select,
            self.btn_select,
            self.type_select,
            self.key_entry,
            self.repeat_infinite,
            self.repeat_finite,
            self.repeat_entry,
            self.duration_check,
            self.duration_hours,
            self.duration_mins,
            self.duration_secs,
        ]
        self._update_action_controls()
        self._update_repeat_entry_state()
        self._update_duration_entry_state()

    def create_section(self, title, master=None, side="top"):
        frame = ctk.CTkFrame(
            master if master is not None else self,
            corner_radius=14,
        )
        frame.pack(side=side, fill="both", expand=True, padx=6, pady=6)
        ctk.CTkLabel(frame, text=title, font=ctk.CTkFont(size=14, weight="bold")).pack(
            anchor="w", padx=12, pady=(10, 2)
        )
        return frame

    def create_entry(self, master, default, label_text):
        container = ctk.CTkFrame(master, fg_color="transparent")
        container.pack(side="left", fill="x", expand=True, padx=6, pady=8)
        entry = ctk.CTkEntry(container, width=72, justify="center")
        entry.insert(0, default)
        entry.pack(fill="x", pady=(0, 4))
        ctk.CTkLabel(container, text=label_text, text_color=("gray35", "gray70")).pack()
        return entry

    @staticmethod
    def format_key(key):
        if hasattr(key, "char") and key.char:
            return str(key.char).upper()
        return str(key).replace("Key.", "").upper()

    def _process_events(self):
        if self._closing:
            return
        while True:
            try:
                callback, args = self._ui_events.get_nowait()
            except queue.Empty:
                break
            callback(*args)

        self.after(100, self._process_events)

    def _update_repeat_entry_state(self):
        state = (
            "normal"
            if self._engine_available and not self._running and self.repeat_var.get() == "Finito"
            else "disabled"
        )
        self.repeat_entry.configure(state=state)

    def _update_action_controls(self, *_):
        editable = self._engine_available and not self._running
        is_mouse = self.action_var.get() == "Mouse"
        mouse_state = "normal" if editable and is_mouse else "disabled"
        keyboard_state = "normal" if editable and not is_mouse else "disabled"
        if is_mouse:
            self.frame_keyboard_options.pack_forget()
            self.frame_mouse_options.pack(fill="x", padx=6, pady=(0, 4))
        else:
            self.frame_mouse_options.pack_forget()
            self.frame_keyboard_options.pack(fill="x", padx=12, pady=(0, 8))
        self.btn_select.configure(state=mouse_state)
        self.type_select.configure(state=mouse_state)
        self.key_entry.configure(state=keyboard_state)

    def _update_duration_entry_state(self):
        enabled = (
            self._engine_available
            and not self._running
            and self.duration_var.get()
        )
        state = "normal" if enabled else "disabled"
        for entry in (self.duration_hours, self.duration_mins, self.duration_secs):
            entry.configure(state=state)

    def set_controller_callbacks(self, on_start, on_stop, on_record_hotkey):
        self._callbacks = {
            "start": on_start,
            "stop": on_stop,
            "record_hotkey": on_record_hotkey,
        }

    def _request_start(self):
        callback = self._callbacks.get("start")
        if callback is not None:
            callback()

    def _request_stop(self):
        callback = self._callbacks.get("stop")
        if callback is not None:
            callback()

    def _request_hotkey_change(self):
        callback = self._callbacks.get("record_hotkey")
        if callback is not None:
            callback()

    def run_on_ui(self, callback, *args):
        if not self._closing:
            self._ui_events.put((callback, args))

    def get_form_values(self):
        return {
            "interval_minutes": self.mins.get(),
            "interval_seconds": self.secs.get(),
            "interval_milliseconds": self.msecs.get(),
            "action_type": "mouse" if self.action_var.get() == "Mouse" else "keyboard",
            "mouse_button": self.btn_select.get(),
            "click_type": self.type_select.get(),
            "key": self.key_entry.get(),
            "repeat_mode": self.repeat_var.get(),
            "repeat_count": self.repeat_entry.get(),
            "duration_enabled": self.duration_var.get(),
            "duration_hours": self.duration_hours.get(),
            "duration_minutes": self.duration_mins.get(),
            "duration_seconds": self.duration_secs.get(),
        }

    def set_engine_available(self, available, status=None, error=False):
        self._engine_available = available
        self.set_running(self._running, status, error)

    def set_hotkey(self, key):
        self._hotkey = key
        self._hotkey_available = key is not None
        if key is None:
            self.lbl_hotkey.configure(text="Atalho global indisponível")
            self.btn_start.configure(text="Iniciar")
        else:
            key_text = self.format_key(key)
            self.lbl_hotkey.configure(text=key_text)
            self.btn_start.configure(text=f"Iniciar")
        self._update_hotkey_button_state()

    def set_hotkey_recording(self, recording):
        self._hotkey_recording = recording
        if recording:
            self.lbl_hotkey.configure(text="Pressione a tecla desejada...")
            self.btn_change_hotkey.configure(text="...", state="disabled")
        else:
            self.btn_change_hotkey.configure(text="⚙")
            self._update_hotkey_button_state()

    def set_status(self, status, error=False):
        self.lbl_status.configure(
            text=status,
            text_color="#d9534f" if error else ("gray35", "gray70"),
        )

    def set_running(self, running, status=None, error=False):
        self._running = running
        editable = self._engine_available and not running
        settings_state = "normal" if editable else "disabled"
        for widget in self._settings_widgets:
            widget.configure(state=settings_state)
        self._update_action_controls()
        self._update_repeat_entry_state()
        self._update_duration_entry_state()
        self.btn_start.configure(state="normal" if editable else "disabled")
        self.btn_stop.configure(state="normal" if running else "disabled")
        self._update_hotkey_button_state()
        if status is not None:
            self.set_status(status, error)

    def _update_hotkey_button_state(self):
        enabled = self._engine_available and self._hotkey_available and not self._running
        if not self._hotkey_recording:
            self.btn_change_hotkey.configure(state="normal" if enabled else "disabled")

    def destroy(self):
        self._closing = True
        super().destroy()