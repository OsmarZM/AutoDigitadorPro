"""
Script para compilação do executável .exe com PyInstaller.
Gera um arquivo standalone único na pasta 'dist/AutoDigitador.exe'.
"""

import os
import sys
import subprocess
import customtkinter

def build():
    print("==================================================")
    print("      Iniciando compilação do AutoDigitador Pro   ")
    print("==================================================")

    # Obter o caminho da pasta do CustomTkinter para incluir temas e fontes
    ctk_path = os.path.dirname(customtkinter.__file__)
    print(f"[+] Localização do CustomTkinter: {ctk_path}")

    # Separador de add-data no Windows é ';'
    ctk_data_arg = f"{ctk_path};customtkinter/"

    cmd = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--noconfirm",
        "--onedir",             # Modo pasta/executável otimizado para abertura instantânea
        "--windowed",           # Sem janela de prompt preta (GUI pura)
        "--name", "AutoDigitadorPro",
        "--add-data", ctk_data_arg,
        "--collect-all", "customtkinter",
        "--collect-all", "pynput",
        "run.py"
    ]

    print(f"[+] Executando: {' '.join(cmd)}")
    result = subprocess.run(cmd)

    if result.returncode == 0:
        print("\n==================================================")
        print(" [SUCESSO] Compilação concluída!")
        print(" O executável está disponível em: dist/AutoDigitadorPro/AutoDigitadorPro.exe")
        print("==================================================")
    else:
        print("\n[ERRO] Falha na compilação.")

if __name__ == "__main__":
    build()
