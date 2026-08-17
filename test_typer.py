"""
Script de teste unitário da lógica do typer.
"""

import time
from src.core.typer import HumanTyper, _send_unicode_char

def test_typer_logic():
    print("[TESTE] Iniciando verificação do HumanTyper...")
    typer = HumanTyper()
    
    finished = False
    progress_chars = []
    
    def on_prog(curr, tot, pct, ch):
        progress_chars.append(ch)
        
    def on_fin():
        nonlocal finished
        finished = True
        
    test_text = "Teste de Acentuação: Ação, Café, Maçã & Emojis."
    
    # Inicia teste de digitação (modo rápido para validação)
    typer.start_typing_async(
        text=test_text,
        delay_ms=2.0,
        human_mode=False,
        on_progress=on_prog,
        on_finished=on_fin
    )
    
    timeout = 10
    start = time.time()
    while not finished and (time.time() - start) < timeout:
        time.sleep(0.05)
        
    assert finished, "O processo de digitação não concluiu a tempo."
    assert len(progress_chars) == len(test_text), f"Esperado {len(test_text)} caracteres, obtido {len(progress_chars)}"
    print(f"[SUCESSO] Digitador processou todos os {len(progress_chars)} caracteres com sucesso!")

if __name__ == "__main__":
    test_typer_logic()
