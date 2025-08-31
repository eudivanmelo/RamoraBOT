import os
import sys

def load_stylesheet(name):
    """Carrega um arquivo de estilo CSS."""
    base_dir = os.path.dirname(os.path.dirname(__file__))  # Sobe para a raiz do projeto
    style_path = os.path.join(base_dir, "gui", "styles", f"{name}")
    try:
        with open(style_path, "r") as f:
            return f.read()
    except FileNotFoundError:
        raise FileNotFoundError(f"Arquivo de estilo '{name}' não encontrado.")

def load_svg_icon_path(name):
    """Carrega um arquivo de ícone SVG."""
    base_dir = os.path.dirname(os.path.dirname(__file__))  # Sobe para a raiz do projeto
    icon_path = os.path.join(base_dir, "gui", "icons", f"{name}")
    try:
        return icon_path
    except FileNotFoundError:
        raise FileNotFoundError(f"Arquivo de ícone '{name}' não encontrado.")
    
def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)