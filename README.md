<div align="center">

# ⚡ AutoDigitador Pro

**Simulador de Digitação Humana Inteligente para Formulários e Campos Protegidos**

[![Python Version](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/)
[![GUI](https://img.shields.io/badge/GUI-CustomTkinter-brightgreen.svg)](https://github.com/TomSchimansky/CustomTkinter)
[![Platform](https://img.shields.io/badge/platform-Windows-0078d7.svg)](https://www.microsoft.com/windows)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

*Preencha caixas de texto que bloqueiam o comando "Colar" (`Ctrl+V`) simulando uma digitação humana natural via API nativa do Windows.*

</div>

---

## 📖 Sobre o Projeto

Muitos sistemas corporativos, portais bancários, conexões remotas (**AnyDesk**, **TeamViewer**, **RDP/VNC**), terminais e páginas web desabilitam deliberadamente o atalho de colar (`Ctrl+V`) ou o menu de contexto.

O **AutoDigitador Pro** foi desenvolvido para resolver esse problema de forma elegante:
- Ele injeta caracteres diretamente através da API nativa do Windows (`SendInput` via `KEYEVENTF_UNICODE`).
- Simula o ritmo de uma pessoa real digitando (*human jitter* com micro-variações milimétricas e pausas após pontuações).
- Garante **100% de compatibilidade com acentuação em português** (`ç`, `ã`, `é`, `ô`, etc.), símbolos, quebras de linha (`Enter`) e tabulações (`Tab`).

---

## ✨ Principais Recursos

- 🎭 **Modo Humano Realista**: Variação aleatória do atraso entre teclas e pausas naturais em pontuações (`.`, `,`, `!`, `?`, `\n`).
- ⚡ **Modo Constante / Rápido**: Digitação com velocidade fixa e configurável para quem precisa de máxima produtividade.
- 🇧🇷 **Suporte Total a Acentuação e Emojis**: Digita sem depender do layout de teclado configurado, evitando erros comuns de ABNT2.
- ⌨️ **Atalhos Globais (Hotkeys)**: Inicie a digitação em qualquer janela usando atalhos como `F8`, `F7` ou `Ctrl+Alt+V`.
- 🛑 **Parada de Emergência Imediata**: Tecla `ESC` cancela instantaneamente a digitação a qualquer momento.
- ⏳ **Contagem Regressiva**: Opção de contagem regressiva (ex: 3s ou 5s) com auto-minimização para focar no campo desejado.
- 📌 **Sempre no Topo**: Mantenha a janela flutuando sobre seus outros programas.
- 📝 **Ambiente de Teste Integrado**: Botão rápido para abrir o Bloco de Notas e testar com segurança.
- 📦 **Compilável em .exe**: Script pronto para gerar executável standalone portátil sem necessidade de Python instalado.

---

## 🖥️ Demonstração da Interface

```
+-----------------------------------------------------------------------+
|  ⚡ AutoDigitador Pro                         [📌 Sempre no Topo]     |
|  Preencha formulários simulando digitação humana natural              |
+-----------------------------------------------------------------------+
|  Texto a ser digitado:             150 caracteres • 24 palavras       |
|  +-----------------------------------------------------------------+  |
|  | Cole ou digite seu texto aqui com suporte total a acentos:      |  |
|  | Ação, Café, Maçã, Quebras de linha e muito mais...             |  |
|  +-----------------------------------------------------------------+  |
|  [📋 Colar do Clipboard]  [🧹 Limpar]       [📝 Testar no Notepad]    |
+-----------------------------------------------------------------------+
|  ⚙️ Configurações:                                                    |
|  [X] Digitação Humana Realista      Atalho Iniciar: [ F8 v ]          |
|  Velocidade: 40 ms (~250 CPM)       Contagem: [ 3 segundos v ]        |
+-----------------------------------------------------------------------+
|  [ ▶ INICIAR DIGITAÇÃO (F8) ]     [ ⏸ Pausar ]     [ ⏹ PARAR (ESC) ] |
|  [========================== Progress Bar ==========================] |
|  💡 Dica: Clique no campo alvo e aperte F8 para começar.              |
+-----------------------------------------------------------------------+
```

---

## 🚀 Como Executar

### Pré-requisitos
- Sistema Operacional: **Windows 10 ou Windows 11**
- Python 3.10+ (apenas se for rodar pelo código fonte)

### 1. Clonar o Repositório
```bash
git clone https://github.com/SEU_USUARIO/AutoDigitadorPro.git
cd AutoDigitadorPro
```

### 2. Criar e Ativar Ambiente Virtual
```bash
python -m venv .venv
.venv\Scripts\activate
```

### 3. Instalar Dependências
```bash
pip install -r requirements.txt
```

### 4. Iniciar a Aplicação
```bash
python run.py
```
*Ou simplesmente dê um duplo clique no arquivo `executar.bat`.*

---

## 📦 Como Gerar o Executável (.exe)

Você pode compilar o projeto em um executável autônomo (não necessita de Python instalado para rodar):

```bash
python build_exe.py
```
*Ou dê um duplo clique no arquivo `compilar.bat`.*

O arquivo executável será gerado em:
```
dist/AutoDigitadorPro/AutoDigitadorPro.exe
```

---

## 🎯 Guia de Uso

1. Abra o **AutoDigitador Pro**.
2. Cole o texto desejado no campo de texto (ou use o botão **📋 Colar da Área de Transferência**).
3. Posicione o cursor no campo de texto protegido:
   - **Forma mais rápida**: Deixe o AutoDigitador aberto, clique na caixa de texto do seu site/programa e pressione **`F8`**.
   - **Forma com Contagem**: Clique no botão **`▶ INICIAR DIGITAÇÃO`**, a janela será minimizada e após 3 segundos a digitação começará automaticamente onde o cursor estiver.
4. Para cancelar ou pausar a digitação:
   - Aperte a tecla **`ESC`** para abortar imediatamente.
   - Ou use o botão **`⏸ Pausar`** na interface.

---

## 📁 Estrutura de Diretórios

```
AutoDigitador/
├── dist/                      # Executável compilado
├── src/
│   ├── core/
│   │   ├── typer.py           # Injeção nativa SendInput (Unicode) e jitter humano
│   │   └── hotkeys.py         # Listener de atalhos globais de teclado
│   ├── ui/
│   │   └── app.py             # Interface gráfica moderna CustomTkinter
│   └── main.py                # Ponto de entrada do sistema
├── build_exe.py               # Script de compilação PyInstaller
├── test_typer.py              # Teste automatizado de digitação
├── executar.bat               # Atalho de execução direta no Windows
├── compilar.bat               # Atalho de compilação no Windows
├── requirements.txt           # Dependências do projeto
├── .gitignore                 # Arquivos ignorados pelo Git
├── LICENSE                    # Licença MIT
└── README.md                  # Documentação do projeto
```

---

## 🛠️ Tecnologias Utilizadas

- [Python 3](https://www.python.org/)
- [CustomTkinter](https://github.com/TomSchimansky/CustomTkinter) - Interface moderna e responsiva em Dark Mode
- [Pynput](https://github.com/moses-palmer/pynput) - Captura de atalhos globais do teclado
- [Windows ctypes / SendInput](https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-sendinput) - Injeção de teclas Unicode
- [PyInstaller](https://pyinstaller.org/) - Empacotamento para binário `.exe`

---

## 📄 Licença

Distribuído sob a licença MIT. Consulte [LICENSE](LICENSE) para obter mais informações.
