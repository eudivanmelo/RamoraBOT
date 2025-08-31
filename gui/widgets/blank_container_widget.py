from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QSizePolicy
from PyQt6.QtCore import Qt

from settings import PROJECT_NAME, PROJECT_VERSION, PROJECT_AUTHORS

class BlankContainerWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)

        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

        self._layout = QVBoxLayout()
        self._layout.setAlignment(Qt.AlignmentFlag.AlignVCenter)
        self._layout.setSpacing(0)

        # Nome e versão do bot
        title = QLabel(f"<b>{PROJECT_NAME}</b> <span style='color:#007acc;'>v{PROJECT_VERSION}</span>")
        title.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        title.setStyleSheet("font-size: 22px; font-family: Consolas;")
        title.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        self._layout.addWidget(title)
        
        # Autores
        authors = QLabel(f"<b>Autores:</b> {', '.join(PROJECT_AUTHORS)}")
        authors.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        authors.setStyleSheet("font-size: 12px; margin-bottom: 8px;")
        authors.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        self._layout.addWidget(authors)

        # Link para o repositório
        repo_label = QLabel("<a href='https://github.com/eudivanmelo/RamoraBOT'>Ver no GitHub</a>")
        repo_label.setOpenExternalLinks(True)
        repo_label.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        repo_label.setStyleSheet("font-size: 12px; margin-bottom: 24px;")
        repo_label.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        self._layout.addWidget(repo_label)

        # Orientações de uso
        instructions = QLabel(
            "<p style='line-height: 0.5;'>Selecione um personagem na lista à direita para ver os detalhes.</p>"
            "<p style='line-height: 0.5;'>Use o botão <b>+</b> para adicionar um novo grupo ou personagem.</p>"
            "<p style='line-height: 0.5;'>Clique com o botão direito para acessar opções rápidas.</p>"
            "<p>Personalize as configurações de teclas e grupos pelo menu superior.</p>"
        )
        instructions.setWordWrap(True)
        instructions.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        instructions.setStyleSheet("font-size: 15px; color: #aaaaaa;")
        instructions.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        self._layout.addWidget(instructions)

        self.setLayout(self._layout)