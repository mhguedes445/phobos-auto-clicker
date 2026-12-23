from core.clicker_engine import ClickerEngine
from core.hotkey_manager import HotkeyManager
from core.settings import ClickerSettings


class ClickerController:
    def __init__(self, view, engine_factory=ClickerEngine, hotkey_manager_factory=HotkeyManager):
        self.view = view
        self.engine = None
        self._engine_factory = engine_factory
        self.hotkey_manager = hotkey_manager_factory(
            on_hotkey=lambda: self.view.run_on_ui(self.toggle),
            on_hotkey_changed=lambda key: self.view.run_on_ui(self._hotkey_changed, key),
        )

        self.view.set_controller_callbacks(
            on_start=self.toggle,
            on_stop=self.stop,
            on_record_hotkey=self.start_recording_hotkey,
        )
        self._start_engine()
        self._start_hotkey_manager()

    def _start_engine(self):
        try:
            self.engine = self._engine_factory(
                on_finish_callback=lambda: self.view.run_on_ui(
                    self._finished, self.engine.finish_reason
                ),
                on_error_callback=lambda error: self.view.run_on_ui(self._failed, error),
            )
            self.engine.start()
            self.view.set_engine_available(True, "Pronto para iniciar.")
        except Exception as error:
            self.engine = None
            self.view.set_engine_available(
                False,
                f"Não foi possível iniciar o controle de mouse e teclado: {error}",
                error=True,
            )

    def _start_hotkey_manager(self):
        try:
            hotkey = self.hotkey_manager.start()
            self.view.set_hotkey(hotkey)
        except Exception as error:
            self.view.set_hotkey(None)
            if self.engine is not None:
                self.view.set_status(
                    f"Atalho global indisponível; use os botões. Detalhes: {error}"
                )

    def toggle(self):
        if self.hotkey_manager.is_recording or self.engine is None:
            return
        if self.engine.is_running():
            self.stop()
            return

        try:
            settings = ClickerSettings.from_form(
                self.view.get_form_values(), self.engine.button_map
            )
        except (KeyError, ValueError) as error:
            self.view.set_status(str(error), error=True)
            return

        self.engine.start_clicking(
            settings.interval,
            settings.action_type,
            settings.target,
            settings.clicks_per_action,
            settings.repeat_count,
            settings.duration,
        )
        self.view.set_running(True, "Em execução. Use Parar ou o atalho global para interromper.")

    def stop(self):
        if self.engine is None:
            return
        self.engine.stop_clicking()
        self.view.set_running(False, "Ações interrompidas.")

    def start_recording_hotkey(self):
        if not self.hotkey_manager.start_recording():
            return
        self.view.set_hotkey_recording(True)
        self.view.set_status("Aguardando uma tecla para o atalho global.")

    def _hotkey_changed(self, key):
        self.view.set_hotkey_recording(False)
        self.view.set_hotkey(key)
        self.view.set_status("Atalho atualizado.")

    def _finished(self, reason):
        status = (
            "Concluído: o limite de tempo foi atingido."
            if reason == "duration"
            else "Concluído: a quantidade configurada de ações foi atingida."
        )
        self.view.set_running(False, status)

    def _failed(self, error):
        self.view.set_running(False, f"Falha ao executar a ação: {error}", error=True)

    def close(self):
        self.hotkey_manager.stop()
        if self.engine is not None:
            self.engine.exit()
            if self.engine.is_alive():
                self.engine.join(timeout=1)
        self.view.destroy()