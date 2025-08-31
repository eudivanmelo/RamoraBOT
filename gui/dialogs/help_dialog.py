import json

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QPushButton,
    QLabel, QScrollArea, QFrame, QSpacerItem, QSizePolicy, QWidget
)
from PyQt6.QtCore import Qt

from utils import load_stylesheet, resource_path
from settings import TITLE_DISPLAY

class HelpDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle(f"Ajuda - {TITLE_DISPLAY}")
        self.setMinimumSize(600, 400)
        self.setWindowModality(Qt.WindowModality.ApplicationModal)
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)

        self.setStyleSheet(load_stylesheet("help_dialog.qss"))

        self.current_language = 'pt'
        self.help_data = self.load_help_data()

        main_layout = QVBoxLayout(self)

        # Botão de alternar idioma
        language_layout = QHBoxLayout()
        self.language_button = QPushButton('English' if self.current_language == 'pt' else 'Português')
        self.language_button.clicked.connect(self.toggle_language)
        self.language_button.setFixedWidth(120)
        language_layout.addItem(QSpacerItem(20, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum))
        language_layout.addWidget(self.language_button)
        language_layout.addItem(QSpacerItem(20, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum))
        main_layout.addLayout(language_layout)

        # Área de conteúdo com scroll
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        self.content_widget = QWidget()
        self.content_layout = QVBoxLayout(self.content_widget)
        scroll.setWidget(self.content_widget)
        main_layout.addWidget(scroll)

        # Botão fechar
        close_btn = QPushButton("Fechar")
        close_btn.clicked.connect(self.accept)
        main_layout.addWidget(close_btn, alignment=Qt.AlignmentFlag.AlignRight)

        self.update_content()

    def load_help_data(self):
        try:
            help_path = resource_path('help.json')
            with open(help_path, 'r', encoding='utf-8') as file:
                return json.load(file)
        except Exception as e:
            print(f"Erro ao carregar help.json: {e}")
            return {}

    def create_section(self, title, topics):
        section = QFrame()
        layout = QVBoxLayout(section)

        # Título da seção
        title_label = QLabel(title)
        title_label.setStyleSheet("""
            QLabel {
                color: #ffffff;
                font-size: 18px;
                font-weight: bold;
                padding: 5px;
            }
        """)
        layout.addWidget(title_label)

        # Tópicos
        for topic in topics:
            topic_frame = QFrame()
            topic_frame.setStyleSheet("""
                QFrame {
                    background-color: #232323;
                    border-radius: 5px;
                    margin: 2px;
                    padding: 5px;
                }
            """)
            topic_layout = QVBoxLayout(topic_frame)

            # Título do tópico
            topic_title = QLabel(topic['title'])
            topic_title.setStyleSheet("""
                QLabel {
                    color: #ffffff;
                    font-size: 16px;
                    font-weight: bold;
                }
            """)
            topic_layout.addWidget(topic_title)

            # Conteúdo do tópico
            topic_content = QLabel(topic['content'])
            topic_content.setWordWrap(True)
            topic_content.setStyleSheet("""
                QLabel {
                    color: #d4d4d4;
                    font-size: 14px;
                    padding: 5px;
                }
            """)
            topic_layout.addWidget(topic_content)

            layout.addWidget(topic_frame)

        return section

    def update_content(self):
        # Limpa o layout atual
        while self.content_layout.count():
            child = self.content_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()

        # Obtém os dados do idioma atual
        language_data = self.help_data.get(self.current_language, {})

        # Adiciona cada seção
        for section_key, section_data in language_data.items():
            section = self.create_section(
                section_data['title'],
                section_data['topics']
            )
            self.content_layout.addWidget(section)

        self.content_layout.addStretch()

    def toggle_language(self):
        self.current_language = 'en' if self.current_language == 'pt' else 'pt'
        self.language_button.setText('Português' if self.current_language == 'en' else 'English')
        self.update_content()