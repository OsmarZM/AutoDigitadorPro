"""
Ponto de entrada principal do AutoDigitador Pro.
"""

import sys
import os

# Adicionar a raiz do projeto ao sys.path para garantir imports relativos e absolutos
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(current_dir)
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from src.ui.app import AutoDigitadorApp


def main():
    app = AutoDigitadorApp()
    app.mainloop()


if __name__ == "__main__":
    main()
