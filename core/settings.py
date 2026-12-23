from dataclasses import dataclass


@dataclass(frozen=True)
class ClickerSettings:
    interval: float
    action_type: str
    target: object
    clicks_per_action: int
    repeat_count: int | None
    duration: int | None

    @classmethod
    def from_form(cls, values, button_map):
        try:
            minutes = int(values["interval_minutes"])
            seconds = int(values["interval_seconds"])
            milliseconds = int(values["interval_milliseconds"])
        except ValueError as error:
            raise ValueError("Informe apenas números inteiros no intervalo.") from error

        if not 0 <= minutes <= 59 or not 0 <= seconds <= 59:
            raise ValueError("Minutos e segundos devem estar entre 0 e 59.")
        if not 0 <= milliseconds <= 999:
            raise ValueError("Milissegundos devem estar entre 0 e 999.")

        interval = minutes * 60 + seconds + milliseconds / 1000
        if interval <= 0:
            raise ValueError("O intervalo precisa ser maior que zero.")

        action_type = values["action_type"]
        if action_type == "mouse":
            target = button_map[values["mouse_button"]]
            clicks_per_action = 2 if values["click_type"] == "Duplo" else 1
        else:
            target = cls._parse_key(values["key"])
            clicks_per_action = 1

        repeat_count = None
        if values["repeat_mode"] == "Finito":
            try:
                repeat_count = int(values["repeat_count"])
            except ValueError as error:
                raise ValueError("Informe um número de ações válido.") from error
            if repeat_count < 1:
                raise ValueError("A quantidade de ações deve ser pelo menos 1.")

        duration = None
        if values["duration_enabled"]:
            try:
                hours = int(values["duration_hours"])
                duration_minutes = int(values["duration_minutes"])
                duration_seconds = int(values["duration_seconds"])
            except ValueError as error:
                raise ValueError("Informe apenas números inteiros no limite de tempo.") from error
            if not 0 <= hours <= 9999:
                raise ValueError("Horas do limite devem estar entre 0 e 9999.")
            if not 0 <= duration_minutes <= 59 or not 0 <= duration_seconds <= 59:
                raise ValueError("Minutos e segundos do limite devem estar entre 0 e 59.")
            duration = hours * 3600 + duration_minutes * 60 + duration_seconds
            if duration <= 0:
                raise ValueError("O limite de tempo precisa ser maior que zero.")

        return cls(interval, action_type, target, clicks_per_action, repeat_count, duration)

    @staticmethod
    def _parse_key(value):
        value = value.strip()
        if len(value) == 1:
            return value

        aliases = {
            "espaço": "space",
            "barra de espaço": "space",
            "return": "enter",
            "escape": "esc",
        }
        key_name = aliases.get(value.casefold(), value.casefold())
        try:
            from pynput.keyboard import Key

            return getattr(Key, key_name)
        except AttributeError as error:
            raise ValueError(
                "Informe um caractere ou uma tecla especial válida, como espaço, enter ou F1."
            ) from error