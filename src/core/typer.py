"""
Módulo Typer - Simulador de Digitação Humana via Windows API SendInput (Unicode).
Garante compatibilidade total com caracteres acentuados (ã, ç, é), quebras de linha e emojis.
"""

import ctypes
import time
import random
import threading
from typing import Callable, Optional

# Constantes da API do Windows
INPUT_KEYBOARD = 1
KEYEVENTF_KEYUP = 0x0002
KEYEVENTF_UNICODE = 0x0004
VK_RETURN = 0x0D
VK_TAB = 0x09


class KEYBDINPUT(ctypes.Structure):
    _fields_ = [
        ("wVk", ctypes.c_ushort),
        ("wScan", ctypes.c_ushort),
        ("dwFlags", ctypes.c_ulong),
        ("time", ctypes.c_ulong),
        ("dwExtraInfo", ctypes.POINTER(ctypes.c_ulong)),
    ]


class HARDWAREINPUT(ctypes.Structure):
    _fields_ = [
        ("uMsg", ctypes.c_ulong),
        ("wParamL", ctypes.c_short),
        ("wParamH", ctypes.c_ushort),
    ]


class MOUSEINPUT(ctypes.Structure):
    _fields_ = [
        ("dx", ctypes.c_long),
        ("dy", ctypes.c_long),
        ("mouseData", ctypes.c_ulong),
        ("dwFlags", ctypes.c_ulong),
        ("time", ctypes.c_ulong),
        ("dwExtraInfo", ctypes.POINTER(ctypes.c_ulong)),
    ]


class INPUT_UNION(ctypes.Union):
    _fields_ = [
        ("ki", KEYBDINPUT),
        ("mi", MOUSEINPUT),
        ("hi", HARDWAREINPUT),
    ]


class INPUT(ctypes.Structure):
    _fields_ = [
        ("type", ctypes.c_ulong),
        ("union", INPUT_UNION),
    ]


def _send_unicode_char(char: str):
    """Envia um único caractere Unicode diretamente via SendInput do Windows."""
    if char == "\r":
        return

    user32 = ctypes.windll.user32

    if char == "\n":
        # Simular tecla Enter
        inp_down = INPUT(
            type=INPUT_KEYBOARD,
            union=INPUT_UNION(
                ki=KEYBDINPUT(wVk=VK_RETURN, wScan=0, dwFlags=0, time=0, dwExtraInfo=None)
            ),
        )
        inp_up = INPUT(
            type=INPUT_KEYBOARD,
            union=INPUT_UNION(
                ki=KEYBDINPUT(
                    wVk=VK_RETURN,
                    wScan=0,
                    dwFlags=KEYEVENTF_KEYUP,
                    time=0,
                    dwExtraInfo=None,
                )
            ),
        )
        user32.SendInput(1, ctypes.byref(inp_down), ctypes.sizeof(INPUT))
        time.sleep(0.005)
        user32.SendInput(1, ctypes.byref(inp_up), ctypes.sizeof(INPUT))
        return

    if char == "\t":
        # Simular tecla Tab
        inp_down = INPUT(
            type=INPUT_KEYBOARD,
            union=INPUT_UNION(
                ki=KEYBDINPUT(wVk=VK_TAB, wScan=0, dwFlags=0, time=0, dwExtraInfo=None)
            ),
        )
        inp_up = INPUT(
            type=INPUT_KEYBOARD,
            union=INPUT_UNION(
                ki=KEYBDINPUT(
                    wVk=VK_TAB,
                    wScan=0,
                    dwFlags=KEYEVENTF_KEYUP,
                    time=0,
                    dwExtraInfo=None,
                )
            ),
        )
        user32.SendInput(1, ctypes.byref(inp_down), ctypes.sizeof(INPUT))
        time.sleep(0.005)
        user32.SendInput(1, ctypes.byref(inp_up), ctypes.sizeof(INPUT))
        return

    # Envio Unicode genérico (para ç, ã, á, emojis, números, letras, símbolos)
    for code_unit in char.encode("utf-16-le"):
        pass  # apenas para validar

    # Em UTF-16, ord(char) nos dá o código
    code_point = ord(char)

    # Se for par de surrogates (emojis especiais)
    utf16_bytes = char.encode("utf-16-le")
    units = [
        int.from_bytes(utf16_bytes[i : i + 2], "little")
        for i in range(0, len(utf16_bytes), 2)
    ]

    for unit in units:
        inp_down = INPUT(
            type=INPUT_KEYBOARD,
            union=INPUT_UNION(
                ki=KEYBDINPUT(
                    wVk=0,
                    wScan=unit,
                    dwFlags=KEYEVENTF_UNICODE,
                    time=0,
                    dwExtraInfo=None,
                )
            ),
        )
        inp_up = INPUT(
            type=INPUT_KEYBOARD,
            union=INPUT_UNION(
                ki=KEYBDINPUT(
                    wVk=0,
                    wScan=unit,
                    dwFlags=KEYEVENTF_UNICODE | KEYEVENTF_KEYUP,
                    time=0,
                    dwExtraInfo=None,
                )
            ),
        )
        user32.SendInput(1, ctypes.byref(inp_down), ctypes.sizeof(INPUT))
        time.sleep(0.002)
        user32.SendInput(1, ctypes.byref(inp_up), ctypes.sizeof(INPUT))


class HumanTyper:
    def __init__(self):
        self._stop_event = threading.Event()
        self._pause_event = threading.Event()
        self._is_typing = False
        self._thread: Optional[threading.Thread] = None

    @property
    def is_typing(self) -> bool:
        return self._is_typing

    def stop(self):
        """Interrompe a digitação imediatamente."""
        self._stop_event.set()

    def pause(self):
        """Pausa a digitação."""
        self._pause_event.set()

    def resume(self):
        """Retoma a digitação."""
        self._pause_event.clear()

    def is_paused(self) -> bool:
        return self._pause_event.is_set()

    def start_typing_async(
        self,
        text: str,
        delay_ms: float = 40.0,
        human_mode: bool = True,
        newline_pause_ms: float = 200.0,
        on_progress: Optional[Callable[[int, int, float, str], None]] = None,
        on_finished: Optional[Callable[[], None]] = None,
        on_stopped: Optional[Callable[[], None]] = None,
    ):
        """Inicia a digitação em uma thread de segundo plano."""
        if self._is_typing:
            return

        self._stop_event.clear()
        self._pause_event.clear()
        self._is_typing = True

        def _worker():
            total = len(text)
            try:
                for idx, char in enumerate(text):
                    if self._stop_event.is_set():
                        if on_stopped:
                            on_stopped()
                        return

                    # Verificar pausa
                    while self._pause_event.is_set():
                        if self._stop_event.is_set():
                            if on_stopped:
                                on_stopped()
                            return
                        time.sleep(0.05)

                    # Enviar caractere
                    _send_unicode_char(char)

                    # Notificar progresso
                    if on_progress:
                        percent = (idx + 1) / total
                        on_progress(idx + 1, total, percent, char)

                    # Calcular atraso
                    if char == "\n":
                        delay = (
                            (newline_pause_ms / 1000.0)
                            if newline_pause_ms > 0
                            else (delay_ms / 1000.0)
                        )
                    elif human_mode:
                        # Variação humana realista (Jitter gaussiano)
                        base_sec = delay_ms / 1000.0
                        jitter = random.uniform(0.6, 1.45)
                        delay = base_sec * jitter

                        # Pequena pausa extra em pontuações
                        if char in [".", "!", "?", ";", ":"]:
                            delay += random.uniform(0.1, 0.25)
                        elif char in [",", "-", "(", ")"]:
                            delay += random.uniform(0.04, 0.1)
                        elif char == " ":
                            delay += random.uniform(0.01, 0.05)
                    else:
                        delay = delay_ms / 1000.0

                    # Dormir com precisão verificando parada
                    end_time = time.perf_counter() + delay
                    while time.perf_counter() < end_time:
                        if self._stop_event.is_set():
                            if on_stopped:
                                on_stopped()
                            return
                        time.sleep(0.002)

                if on_finished and not self._stop_event.is_set():
                    on_finished()

            finally:
                self._is_typing = False

        self._thread = threading.Thread(target=_worker, daemon=True)
        self._thread.start()
