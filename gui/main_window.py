from PyQt6.QtWidgets import QMainWindow, QMessageBox, QHBoxLayout, QWidget, QStackedWidget, QSizePolicy
from PyQt6.QtCore import Qt

from .widgets import (
    CharacterListWidget, 
    MenuBarWidget, 
    BlankContainerWidget, 
    GroupContainerWidget, 
    CharacterContainerWidget
)
from utils import load_stylesheet
from settings import TITLE_DISPLAY

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(TITLE_DISPLAY)
        self.setFixedSize(850, 600)
        self.setWindowFlags(self.windowFlags() & ~Qt.WindowType.WindowMaximizeButtonHint)
        self._start_pos = None
        
        try:
            self.init_ui()
        except FileNotFoundError as e:
            QMessageBox.critical(self, "Erro", str(e))
            import sys
            sys.exit(1)

    def init_ui(self):
        """Inicializa a interface do usuário."""
        self.setStyleSheet(load_stylesheet("main_window.qss"))

        self.menu_bar = MenuBarWidget(self)
        self.setMenuBar(self.menu_bar)

        # Crie um widget central e defina o layout nele
        central_widget = QWidget(self)
        self._layout = QHBoxLayout(central_widget)

        # Criação do widget de personagens
        self.character_list_widget = CharacterListWidget(self)
        self.character_list_widget.itemSelected.connect(self._update_content_widget)
        self._layout.addWidget(self.character_list_widget)
        
        # Criação do widget content
        self._content_widget = QStackedWidget(self)
        self._content_widget.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self._content_widget.addWidget(BlankContainerWidget(self))

        self._group_container = GroupContainerWidget(self)
        self._content_widget.addWidget(self._group_container)
        
        self._character_container = CharacterContainerWidget(self)
        self._content_widget.addWidget(self._character_container)
        self._layout.addWidget(self._content_widget)

        self.setCentralWidget(central_widget)


    def _update_content_widget(self, item_data, item_type):
        """Atualiza o widget de conteúdo com as informações do personagem selecionado."""
        if item_type == "group":
            group_name, players = item_data
            self._group_container.set_title(group_name)
            self._group_container.set_players(players)
            self._content_widget.setCurrentIndex(1)
        elif item_type == "character":
            # Configurar o widget do personagem com os dados
            player_data = item_data
            self._character_container.set_player_data(player_data)
            self._content_widget.setCurrentIndex(2)
        else:
            self._content_widget.setCurrentIndex(0)