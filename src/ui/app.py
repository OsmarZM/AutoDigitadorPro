"""
Interface Gráfica Moderna do AutoDigitador Pro com CustomTkinter.
"""

import os
import sys
import time
import subprocess
import threading
import tkinter as tk
from tkinter import messagebox
import customtkinter as ctk

from src.core.typer import HumanTyper
from src.core.hotkeys import GlobalHotkeyManager

# Configurações globais de aparência do CustomTkinter
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")


class AutoDigitadorApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Configurações da Janela Principal
        self.title("AutoDigitador Pro - Simulador de Digitação Humana")
        self.geometry("820x680")
        self.minsize(760, 640)
        self.configure(fg_color="#1a1a1a")

        # Estados e Controladores
        self.typer = HumanTyper()
        self.countdown_remaining = 0
        self.is_counting_down = False
        self._countdown_cancel = False

        # Configurações de Atalhos
        self.trigger_hotkey_str = "<f8>"
        self.stop_hotkey_str = "<esc>"
        self.hotkey_mgr = GlobalHotkeyManager(
            on_trigger=self._on_hotkey_trigger,
            on_stop=self._on_hotkey_stop,
            trigger_key=self.trigger_hotkey_str,
            stop_key=self.stop_hotkey_str,
        )

        # Construção da Interface
        self._create_widgets()

        # Iniciar listener de atalhos globais
        self.hotkey_mgr.start()

        # Fechamento seguro
        self.protocol("WM_DELETE_WINDOW", self._on_close)

    def _create_widgets(self):
        # Container Principal com padding
        self.main_container = ctk.CTkFrame(self, corner_radius=12)
        self.main_container.pack(fill="both", expand=True, padx=16, pady=16)

        # ----------------- CABEÇALHO -----------------
        header_frame = ctk.CTkFrame(self.main_container, fg_color="transparent")
        header_frame.pack(fill="x", padx=16, pady=(12, 8))

        # Título e Subtítulo
        title_box = ctk.CTkFrame(header_frame, fg_color="transparent")
        title_box.pack(side="left", fill="y")

        title_lbl = ctk.CTkLabel(
            title_box,
            text="⚡ AutoDigitador Pro",
            font=ctk.CTkFont(size=22, weight="bold"),
        )
        title_lbl.pack(anchor="w")

        subtitle_lbl = ctk.CTkLabel(
            title_box,
            text="Preencha formulários e campos protegidos simulando digitação humana natural",
            font=ctk.CTkFont(size=12),
            text_color="gray70",
        )
        subtitle_lbl.pack(anchor="w")

        # Opções Rápidas no Cabeçalho (Sempre no Topo & Tema)
        top_opts = ctk.CTkFrame(header_frame, fg_color="transparent")
        top_opts.pack(side="right", fill="y")

        self.always_on_top_var = ctk.BooleanVar(value=False)
        self.always_on_top_chk = ctk.CTkCheckBox(
            top_opts,
            text="📌 Sempre no Topo",
            variable=self.always_on_top_var,
            command=self._toggle_always_on_top,
            font=ctk.CTkFont(size=12),
        )
        self.always_on_top_chk.pack(side="left", padx=8)

        # ----------------- ÁREA DE TEXTO -----------------
        text_section = ctk.CTkFrame(self.main_container, fg_color="transparent")
        text_section.pack(fill="both", expand=True, padx=16, pady=(4, 8))

        text_header = ctk.CTkFrame(text_section, fg_color="transparent")
        text_header.pack(fill="x", pady=(0, 4))

        ctk.CTkLabel(
            text_header,
            text="Texto a ser digitado:",
            font=ctk.CTkFont(size=14, weight="bold"),
        ).pack(side="left")

        self.stats_lbl = ctk.CTkLabel(
            text_header,
            text="0 caracteres • 0 palavras • 0 linhas",
            font=ctk.CTkFont(size=12),
            text_color="gray60",
        )
        self.stats_lbl.pack(side="right")

        # Caixa de Texto
        self.textbox = ctk.CTkTextbox(
            text_section,
            font=ctk.CTkFont(family="Consolas", size=13),
            wrap="word",
            corner_radius=8,
        )
        self.textbox.pack(fill="both", expand=True, pady=(0, 6))
        self.textbox.bind("<KeyRelease>", self._update_stats)

        # Botões de Ação Rápida do Texto
        actions_bar = ctk.CTkFrame(text_section, fg_color="transparent")
        actions_bar.pack(fill="x")

        self.btn_paste = ctk.CTkButton(
            actions_bar,
            text="📋 Colar da Área de Transferência",
            command=self._paste_clipboard,
            width=210,
            height=30,
            fg_color="#2B5B84",
            hover_color="#1E4160",
        )
        self.btn_paste.pack(side="left", padx=(0, 8))

        self.btn_clear = ctk.CTkButton(
            actions_bar,
            text="🧹 Limpar Texto",
            command=self._clear_text,
            width=110,
            height=30,
            fg_color="#4A4A4A",
            hover_color="#333333",
        )
        self.btn_clear.pack(side="left", padx=(0, 8))

        self.btn_test_notepad = ctk.CTkButton(
            actions_bar,
            text="📝 Abrir Bloco de Notas para Testar",
            command=self._open_notepad_test,
            width=220,
            height=30,
            fg_color="#3A3D40",
            hover_color="#2A2C2E",
        )
        self.btn_test_notepad.pack(side="right")

        # ----------------- PAINEL DE CONFIGURAÇÕES -----------------
        settings_frame = ctk.CTkFrame(self.main_container, corner_radius=10)
        settings_frame.pack(fill="x", padx=16, pady=8)

        settings_grid = ctk.CTkFrame(settings_frame, fg_color="transparent")
        settings_grid.pack(fill="x", padx=12, pady=12)

        # Coluna 1: Modo e Velocidade
        col1 = ctk.CTkFrame(settings_grid, fg_color="transparent")
        col1.pack(side="left", fill="both", expand=True, padx=(0, 10))

        ctk.CTkLabel(
            col1,
            text="⚙️ Modo & Velocidade",
            font=ctk.CTkFont(size=13, weight="bold"),
        ).pack(anchor="w", pady=(0, 4))

        self.human_mode_var = ctk.BooleanVar(value=True)
        self.human_mode_chk = ctk.CTkSwitch(
            col1,
            text="🎭 Digitação Humana Realista (Variações e pausas)",
            variable=self.human_mode_var,
        )
        self.human_mode_chk.pack(anchor="w", pady=4)

        speed_box = ctk.CTkFrame(col1, fg_color="transparent")
        speed_box.pack(fill="x", pady=(4, 0))

        self.speed_label = ctk.CTkLabel(
            speed_box,
            text="Atraso por Caractere: 40 ms (~250 CPM)",
            font=ctk.CTkFont(size=12),
        )
        self.speed_label.pack(anchor="w")

        self.speed_slider = ctk.CTkSlider(
            speed_box,
            from_=5,
            to=200,
            number_of_steps=39,
            command=self._on_speed_change,
        )
        self.speed_slider.set(40)
        self.speed_slider.pack(fill="x", pady=2)

        # Coluna 2: Gatilhos e Atalhos
        col2 = ctk.CTkFrame(settings_grid, fg_color="transparent")
        col2.pack(side="right", fill="both", expand=True, padx=(10, 0))

        ctk.CTkLabel(
            col2,
            text="⌨️ Disparo & Atalhos Globais",
            font=ctk.CTkFont(size=13, weight="bold"),
        ).pack(anchor="w", pady=(0, 4))

        triggers_row = ctk.CTkFrame(col2, fg_color="transparent")
        triggers_row.pack(fill="x", pady=2)

        ctk.CTkLabel(triggers_row, text="Atalho Iniciar:", font=ctk.CTkFont(size=12)).pack(
            side="left"
        )
        self.hotkey_combo = ctk.CTkComboBox(
            triggers_row,
            values=["F8", "F7", "F9", "F10", "F12", "Ctrl+Alt+V"],
            command=self._on_hotkey_changed,
            width=110,
            state="readonly",
        )
        self.hotkey_combo.set("F8")
        self.hotkey_combo.pack(side="left", padx=8)

        ctk.CTkLabel(
            triggers_row,
            text="(Parar: ESC)",
            font=ctk.CTkFont(size=11),
            text_color="gray60",
        ).pack(side="left")

        countdown_row = ctk.CTkFrame(col2, fg_color="transparent")
        countdown_row.pack(fill="x", pady=(6, 0))

        ctk.CTkLabel(
            countdown_row,
            text="Contagem Regressiva (Botão Iniciar):",
            font=ctk.CTkFont(size=12),
        ).pack(side="left")
        self.countdown_combo = ctk.CTkComboBox(
            countdown_row,
            values=["0s (Imediato)", "2 segundos", "3 segundos", "5 segundos", "10 segundos"],
            width=130,
            state="readonly",
        )
        self.countdown_combo.set("3 segundos")
        self.countdown_combo.pack(side="left", padx=8)

        self.minimize_on_start_var = ctk.BooleanVar(value=True)
        self.minimize_on_start_chk = ctk.CTkCheckBox(
            col2,
            text="Minimizar janela durante contagem regressiva",
            variable=self.minimize_on_start_var,
            font=ctk.CTkFont(size=11),
        )
        self.minimize_on_start_chk.pack(anchor="w", pady=(6, 0))

        # ----------------- BARRA DE CONTROLE & STATUS -----------------
        controls_frame = ctk.CTkFrame(self.main_container, corner_radius=10)
        controls_frame.pack(fill="x", padx=16, pady=(4, 12))

        controls_inner = ctk.CTkFrame(controls_frame, fg_color="transparent")
        controls_inner.pack(fill="x", padx=12, pady=12)

        # Botões de Ação Principais
        btns_row = ctk.CTkFrame(controls_inner, fg_color="transparent")
        btns_row.pack(fill="x", pady=(0, 10))

        self.btn_start = ctk.CTkButton(
            btns_row,
            text="▶ INICIAR DIGITAÇÃO (F8)",
            command=self._start_countdown_or_type,
            height=44,
            font=ctk.CTkFont(size=15, weight="bold"),
            fg_color="#1E7E34",
            hover_color="#155D27",
        )
        self.btn_start.pack(side="left", fill="x", expand=True, padx=(0, 6))

        self.btn_pause = ctk.CTkButton(
            btns_row,
            text="⏸ Pausar",
            command=self._toggle_pause,
            height=44,
            width=100,
            font=ctk.CTkFont(size=13, weight="bold"),
            fg_color="#D97706",
            hover_color="#B45309",
            state="disabled",
        )
        self.btn_pause.pack(side="left", padx=6)

        self.btn_stop = ctk.CTkButton(
            btns_row,
            text="⏹ PARAR (ESC)",
            command=self._stop_typing,
            height=44,
            width=140,
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color="#DC2626",
            hover_color="#991B1B",
            state="disabled",
        )
        self.btn_stop.pack(side="right", padx=(6, 0))

        # Barra de Progresso
        self.progress_bar = ctk.CTkProgressBar(controls_inner)
        self.progress_bar.set(0)
        self.progress_bar.pack(fill="x", pady=(0, 8))

        # Status Label
        self.status_lbl = ctk.CTkLabel(
            controls_inner,
            text="💡 Dica: Cole o texto, clique no campo alvo em qualquer janela e pressione F8.",
            font=ctk.CTkFont(size=12),
            text_color="gray70",
        )
        self.status_lbl.pack(anchor="w")

    # ----------------- EVENTOS E MÉTODOS -----------------

    def _toggle_always_on_top(self):
        self.attributes("-topmost", self.always_on_top_var.get())

    def _on_speed_change(self, value):
        ms = int(value)
        cpm = int(60000 / ms) if ms > 0 else 9999
        self.speed_label.configure(text=f"Atraso por Caractere: {ms} ms (~{cpm} CPM)")

    def _update_stats(self, event=None):
        text = self.textbox.get("1.0", "end-1c")
        char_count = len(text)
        words = len(text.split()) if text.strip() else 0
        lines = len(text.splitlines()) if text else 0
        self.stats_lbl.configure(
            text=f"{char_count} caracteres • {words} palavras • {lines} linhas"
        )

    def _paste_clipboard(self):
        try:
            clipboard_text = self.clipboard_get()
            if clipboard_text:
                self.textbox.delete("1.0", "end")
                self.textbox.insert("1.0", clipboard_text)
                self._update_stats()
                self._set_status("Texto colado da área de transferência com sucesso!", "#10B981")
        except Exception:
            self._set_status("Nenhum texto encontrado na área de transferência.", "#F59E0B")

    def _clear_text(self):
        self.textbox.delete("1.0", "end")
        self._update_stats()
        self.progress_bar.set(0)
        self._set_status("Texto limpo.", "gray70")

    def _open_notepad_test(self):
        try:
            subprocess.Popen("notepad.exe")
            self._set_status(
                "Bloco de notas aberto! Clique nele e pressione o atalho para testar.",
                "#3B82F6",
            )
        except Exception as e:
            messagebox.showerror("Erro", f"Não foi possível abrir o bloco de notas: {e}")

    def _on_hotkey_changed(self, choice):
        hotkey_str = f"<{choice.lower()}>"
        if choice == "Ctrl+Alt+V":
            hotkey_str = "<ctrl>+<alt>+v"

        self.trigger_hotkey_str = hotkey_str
        self.hotkey_mgr.update_hotkeys(self.trigger_hotkey_str, self.stop_hotkey_str)
        self.btn_start.configure(text=f"▶ INICIAR DIGITAÇÃO ({choice})")
        self._set_status(f"Atalho de início alterado para: {choice}", "#10B981")

    def _set_status(self, text: str, color: str = "gray70"):
        self.status_lbl.configure(text=text, text_color=color)

    # ----------------- CONTROLE DE DIGITAÇÃO -----------------

    def _on_hotkey_trigger(self):
        """Disparado via Atalho Global em qualquer janela."""
        self.after(0, self._start_typing_immediately)

    def _on_hotkey_stop(self):
        """Disparado via Tecla Global de Emergência (ESC)."""
        self.after(0, self._stop_typing)

    def _start_countdown_or_type(self):
        text = self.textbox.get("1.0", "end-1c")
        if not text:
            messagebox.showwarning(
                "Aviso",
                "Por favor, cole ou digite algum texto antes de iniciar a digitação.",
            )
            return

        if self.typer.is_typing:
            return

        countdown_choice = self.countdown_combo.get()
        if "0s" in countdown_choice:
            self._start_typing_immediately()
            return

        # Extrair segundos
        try:
            seconds = int(countdown_choice.split()[0])
        except Exception:
            seconds = 3

        self._countdown_cancel = False
        self.is_counting_down = True
        self.countdown_remaining = seconds

        if self.minimize_on_start_var.get():
            self.iconify()  # Minimiza para dar foco à janela de trás

        self._update_buttons_state(typing=True)
        self._tick_countdown()

    def _tick_countdown(self):
        if self._countdown_cancel:
            self.is_counting_down = False
            self._update_buttons_state(typing=False)
            self._set_status("Contagem cancelada.", "gray70")
            return

        if self.countdown_remaining > 0:
            self._set_status(
                f"⏳ Posicione o cursor no campo alvo! Digitando em {self.countdown_remaining} segundos...",
                "#F59E0B",
            )
            self.countdown_remaining -= 1
            self.after(1000, self._tick_countdown)
        else:
            self.is_counting_down = False
            self._start_typing_immediately()

    def _start_typing_immediately(self):
        text = self.textbox.get("1.0", "end-1c")
        if not text:
            return

        if self.typer.is_typing:
            return

        self._countdown_cancel = False
        self.is_counting_down = False
        self._update_buttons_state(typing=True)
        self.progress_bar.set(0)

        delay_ms = float(self.speed_slider.get())
        human_mode = self.human_mode_var.get()

        self._set_status("⌨️ Digitando no campo ativo...", "#10B981")

        self.typer.start_typing_async(
            text=text,
            delay_ms=delay_ms,
            human_mode=human_mode,
            on_progress=self._on_typer_progress,
            on_finished=self._on_typer_finished,
            on_stopped=self._on_typer_stopped,
        )

    def _on_typer_progress(self, current: int, total: int, percent: float, char: str):
        # Atualizar UI na thread principal
        def _update():
            self.progress_bar.set(percent)
            self._set_status(
                f"⌨️ Digitando: {current} de {total} caracteres ({int(percent * 100)}%)",
                "#3B82F6",
            )

        self.after(0, _update)

    def _on_typer_finished(self):
        def _finish():
            self.progress_bar.set(1.0)
            self._update_buttons_state(typing=False)
            self._set_status("✅ Concluído! Todo o texto foi digitado com sucesso.", "#10B981")

        self.after(0, _finish)

    def _on_typer_stopped(self):
        def _stopped():
            self._update_buttons_state(typing=False)
            self._set_status("🛑 Digitação interrompida pelo usuário.", "#EF4444")

        self.after(0, _stopped)

    def _toggle_pause(self):
        if not self.typer.is_typing:
            return

        if self.typer.is_paused():
            self.typer.resume()
            self.btn_pause.configure(text="⏸ Pausar", fg_color="#D97706")
            self._set_status("▶ Digitação retomada...", "#10B981")
        else:
            self.typer.pause()
            self.btn_pause.configure(text="▶ Retomar", fg_color="#10B981")
            self._set_status("⏸ Digitação pausada.", "#F59E0B")

    def _stop_typing(self):
        self._countdown_cancel = True
        if self.typer.is_typing:
            self.typer.stop()
        self._update_buttons_state(typing=False)

    def _update_buttons_state(self, typing: bool):
        if typing:
            self.btn_start.configure(state="disabled")
            self.btn_stop.configure(state="normal")
            self.btn_pause.configure(state="normal", text="⏸ Pausar", fg_color="#D97706")
        else:
            self.btn_start.configure(state="normal")
            self.btn_stop.configure(state="disabled")
            self.btn_pause.configure(state="disabled", text="⏸ Pausar")

    def _on_close(self):
        self._stop_typing()
        self.hotkey_mgr.stop()
        self.destroy()
