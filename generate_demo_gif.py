"""
Script para gerar um GIF animado de demonstração do AutoDigitador Pro para o README.
Gera uma animação realista da interface executando a contagem, progresso e conclusão.
"""

import os
import sys
import time
import ctypes
from ctypes import wintypes
from PIL import Image

current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

from src.ui.app import AutoDigitadorApp

PW_RENDERFULLCONTENT = 2

class BITMAPINFOHEADER(ctypes.Structure):
    _fields_ = [
        ('biSize', wintypes.DWORD),
        ('biWidth', wintypes.LONG),
        ('biHeight', wintypes.LONG),
        ('biPlanes', wintypes.WORD),
        ('biBitCount', wintypes.WORD),
        ('biCompression', wintypes.DWORD),
        ('biSizeImage', wintypes.DWORD),
        ('biXPelsPerMeter', wintypes.LONG),
        ('biYPelsPerMeter', wintypes.LONG),
        ('biClrUsed', wintypes.DWORD),
        ('biClrImportant', wintypes.DWORD)
    ]

class BITMAPINFO(ctypes.Structure):
    _fields_ = [
        ('bmiHeader', BITMAPINFOHEADER),
        ('bmiColors', wintypes.DWORD * 3)
    ]

def _capture_window(app):
    app.update_idletasks()
    app.update()
    
    hwnd = ctypes.windll.user32.GetParent(app.winfo_id())
    if not hwnd:
        hwnd = app.winfo_id()
        
    rect = wintypes.RECT()
    ctypes.windll.user32.GetWindowRect(hwnd, ctypes.byref(rect))
    w = rect.right - rect.left
    h = rect.bottom - rect.top
    
    if w <= 0 or h <= 0:
        w, h = 820, 680
        
    hdc_screen = ctypes.windll.user32.GetDC(hwnd)
    hdc_mem = ctypes.windll.gdi32.CreateCompatibleDC(hdc_screen)
    hbitmap = ctypes.windll.gdi32.CreateCompatibleBitmap(hdc_screen, w, h)
    ctypes.windll.gdi32.SelectObject(hdc_mem, hbitmap)
    
    success = ctypes.windll.user32.PrintWindow(hwnd, hdc_mem, PW_RENDERFULLCONTENT)
    if not success:
        ctypes.windll.user32.PrintWindow(hwnd, hdc_mem, 0)
        
    bmi = BITMAPINFO()
    bmi.bmiHeader.biSize = ctypes.sizeof(BITMAPINFOHEADER)
    bmi.bmiHeader.biWidth = w
    bmi.bmiHeader.biHeight = -h
    bmi.bmiHeader.biPlanes = 1
    bmi.bmiHeader.biBitCount = 32
    bmi.bmiHeader.biCompression = 0
    
    buffer = ctypes.create_string_buffer(w * h * 4)
    ctypes.windll.gdi32.GetDIBits(hdc_mem, hbitmap, 0, h, buffer, ctypes.byref(bmi), 0)
    
    img = Image.frombuffer("RGBA", (w, h), buffer, "raw", "BGRA", 0, 1)
    img_rgb = img.convert("RGB")
    
    ctypes.windll.gdi32.DeleteObject(hbitmap)
    ctypes.windll.gdi32.DeleteDC(hdc_mem)
    ctypes.windll.user32.ReleaseDC(hwnd, hdc_screen)
    
    return img_rgb

def generate_gif():
    os.makedirs("assets", exist_ok=True)
    print("[+] Inicializando aplicação para captura de frames do GIF...")
    
    app = AutoDigitadorApp()
    app.minimize_on_start_var.set(False)  # Não minimizar durante o demo para capturar frames
    
    sample_text = (
        "Preenchendo campo protegido com AutoDigitador Pro!\n\n"
        "• Acentuação nativa: Informação, Ações, Café, Maçã, João.\n"
        "• Digitação Humana Realista ativada (Jitter).\n"
        "• Concluído com sucesso no campo alvo!"
    )
    
    app.textbox.insert("1.0", sample_text)
    app._update_stats()
    
    app.update_idletasks()
    app.update()
    time.sleep(1.0)
    
    frames = []
    durations = []
    
    # 1. Estado Inicial (Parado / Pronto)
    print("[+] Gravando estado inicial...")
    img = _capture_window(app)
    for _ in range(8):
        frames.append(img)
        durations.append(150)
        
    # 2. Contagem Regressiva (3.. 2.. 1..)
    print("[+] Gravando contagem regressiva...")
    app._update_buttons_state(typing=True)
    for sec in [3, 2, 1]:
        app._set_status(f"⏳ Posicione o cursor no campo alvo! Digitando em {sec} segundos...", "#F59E0B")
        img = _capture_window(app)
        for _ in range(6):
            frames.append(img)
            durations.append(150)
            
    # 3. Digitação em Progresso (0% a 100%)
    print("[+] Gravando simulação de digitação e barra de progresso...")
    total_chars = len(sample_text)
    steps = 25
    for i in range(1, steps + 1):
        pct = i / steps
        current_chars = int(total_chars * pct)
        app.progress_bar.set(pct)
        app._set_status(f"⌨️ Digitando: {current_chars} de {total_chars} caracteres ({int(pct * 100)}%)", "#3B82F6")
        img = _capture_window(app)
        frames.append(img)
        durations.append(100)
        
    # 4. Concluído com Sucesso
    print("[+] Gravando estado de sucesso final...")
    app.progress_bar.set(1.0)
    app._update_buttons_state(typing=False)
    app._set_status("✅ Concluído! Todo o texto foi digitado com sucesso.", "#10B981")
    img = _capture_window(app)
    for _ in range(15):
        frames.append(img)
        durations.append(150)
        
    # Salvar como GIF otimizado
    gif_path = os.path.join("assets", "demo.gif")
    print(f"[+] Salvando {len(frames)} frames em {gif_path}...")
    
    # Redimensionar suavemente para otimização no GitHub (largura ~720px)
    resized_frames = []
    for f in frames:
        w, h = f.size
        new_w = 720
        new_h = int(h * (new_w / w))
        resized_frames.append(f.resize((new_w, new_h), Image.Resampling.LANCZOS))
        
    resized_frames[0].save(
        gif_path,
        save_all=True,
        append_images=resized_frames[1:],
        duration=durations,
        loop=0,
        optimize=True
    )
    
    print(f"[SUCESSO] GIF de demonstração gerado com sucesso em: {gif_path}")
    app.destroy()

if __name__ == "__main__":
    generate_gif()
