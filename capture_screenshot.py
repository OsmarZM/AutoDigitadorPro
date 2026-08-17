"""
Captura direta de janela via GDI PrintWindow com renderização completa.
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

def capture():
    os.makedirs("assets", exist_ok=True)
    app = AutoDigitadorApp()
    
    sample_text = (
        "Olá! Este é um exemplo de texto sendo digitado pelo AutoDigitador Pro.\n\n"
        "✔ Suporte a caracteres acentuados: Ação, Café, Maçã, Paralelepípedo, Coração.\n"
        "✔ Quebras de linha e tabulações automáticas.\n"
        "✔ Simulação de digitação humana com variações milimétricas de tempo (Jitter).\n\n"
        "Basta clicar na caixa de texto protegida e apertar a tecla F8!"
    )
    app.textbox.insert("1.0", sample_text)
    app._update_stats()
    
    app.update_idletasks()
    app.update()
    time.sleep(1.5)
    app.update()
    
    hwnd = ctypes.windll.user32.GetParent(app.winfo_id())
    if not hwnd:
        hwnd = app.winfo_id()
        
    rect = wintypes.RECT()
    ctypes.windll.user32.GetWindowRect(hwnd, ctypes.byref(rect))
    w = rect.right - rect.left
    h = rect.bottom - rect.top
    
    if w <= 0 or h <= 0:
        w, h = 820, 760
        
    print(f"Dimensões da janela: {w}x{h}, hwnd: {hwnd}")
    
    # Criar DC compatível
    hdc_screen = ctypes.windll.user32.GetDC(hwnd)
    hdc_mem = ctypes.windll.gdi32.CreateCompatibleDC(hdc_screen)
    hbitmap = ctypes.windll.gdi32.CreateCompatibleBitmap(hdc_screen, w, h)
    ctypes.windll.gdi32.SelectObject(hdc_mem, hbitmap)
    
    # PrintWindow
    success = ctypes.windll.user32.PrintWindow(hwnd, hdc_mem, PW_RENDERFULLCONTENT)
    if not success:
        success = ctypes.windll.user32.PrintWindow(hwnd, hdc_mem, 0)
        
    # Obter dados do bitmap
    bmi = BITMAPINFO()
    bmi.bmiHeader.biSize = ctypes.sizeof(BITMAPINFOHEADER)
    bmi.bmiHeader.biWidth = w
    bmi.bmiHeader.biHeight = -h  # top-down
    bmi.bmiHeader.biPlanes = 1
    bmi.bmiHeader.biBitCount = 32
    bmi.bmiHeader.biCompression = 0
    
    buffer = ctypes.create_string_buffer(w * h * 4)
    ctypes.windll.gdi32.GetDIBits(
        hdc_mem, hbitmap, 0, h, buffer, ctypes.byref(bmi), 0
    )
    
    # Salvar com PIL
    img = Image.frombuffer("RGBA", (w, h), buffer, "raw", "BGRA", 0, 1)
    img_rgb = img.convert("RGB")
    
    # Recortar qualquer margem inferior extra da barra de janelas
    # Se houver faixa branca no final, recortar
    crop_h = h
    # Analisar pixels da base para cima
    for y_idx in range(h - 1, 0, -1):
        sample_pixel = img_rgb.getpixel((w // 2, y_idx))
        if sample_pixel != (255, 255, 255):
            crop_h = y_idx + 1
            break
            
    cropped_img = img_rgb.crop((0, 0, w, crop_h))
    out_path = os.path.join("assets", "screenshot.png")
    cropped_img.save(out_path, "PNG")
    print(f"[+] Screenshot perfeito salvo com sucesso em: {out_path} ({w}x{crop_h})")
    
    # Limpeza
    ctypes.windll.gdi32.DeleteObject(hbitmap)
    ctypes.windll.gdi32.DeleteDC(hdc_mem)
    ctypes.windll.user32.ReleaseDC(hwnd, hdc_screen)
    
    app.destroy()

if __name__ == "__main__":
    capture()
