"""
Módulo de Atalhos Globais com pynput.
Permite iniciar e parar a digitação através de atalhos de teclado globais.
"""

from typing import Callable, Optional
from pynput import keyboard
import threading


class GlobalHotkeyManager:
    def __init__(
        self,
        on_trigger: Optional[Callable[[], None]] = None,
        on_stop: Optional[Callable[[], None]] = None,
        trigger_key: str = "<f8>",
        stop_key: str = "<esc>",
    ):
        self.on_trigger = on_trigger
        self.on_stop = on_stop
        self.trigger_key = trigger_key
        self.stop_key = stop_key
        self._listener: Optional[keyboard.GlobalHotKeys] = None
        self._is_running = False
        self._lock = threading.Lock()

    def _handle_trigger(self):
        if self.on_trigger:
            self.on_trigger()

    def _handle_stop(self):
        if self.on_stop:
            self.on_stop()

    def start(self):
        with self._lock:
            if self._is_running:
                return

            hotkey_map = {}
            if self.trigger_key:
                hotkey_map[self.trigger_key] = self._handle_trigger
            if self.stop_key:
                hotkey_map[self.stop_key] = self._handle_stop

            if hotkey_map:
                try:
                    self._listener = keyboard.GlobalHotKeys(hotkey_map)
                    self._listener.start()
                    self._is_running = True
                except Exception as e:
                    print(f"Erro ao iniciar hotkeys globais: {e}")

    def update_hotkeys(self, trigger_key: str, stop_key: str):
        with self._lock:
            was_running = self._is_running
            self.stop()
            self.trigger_key = trigger_key
            self.stop_key = stop_key
            if was_running:
                self.start()

    def stop(self):
        with self._lock:
            if not self._is_running:
                return
            if self._listener:
                try:
                    self._listener.stop()
                except Exception:
                    pass
                self._listener = None
            self._is_running = False
