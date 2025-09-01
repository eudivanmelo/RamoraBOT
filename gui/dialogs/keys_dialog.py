import json
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton,
    QSpacerItem, QSizePolicy, QWidget, QFrame
)
from PyQt6.QtCore import Qt
from utils import load_stylesheet, resource_path
from settings import TITLE_DISPLAY

class KeysDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle(f"Configurações de Teclas - {TITLE_DISPLAY}")
        self.setMinimumSize(700, 520)
        self.setMaximumSize(700, 520)
        self.resize(700, 520)
        
        self.setWindowModality(Qt.WindowModality.ApplicationModal)
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        self.setStyleSheet(load_stylesheet("keys_dialog.qss"))

        self.keys_data = self.load_keys_data()

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(24, 18, 24, 18)
        main_layout.setSpacing(8)
        main_layout.setSizeConstraint(QVBoxLayout.SizeConstraint.SetFixedSize)

        # Título
        title = QLabel("Keys Settings for All")
        title.setStyleSheet("font-weight: bold; font-size: 22px; font-family: Consolas")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(title)

        # Legenda de cores
        legend_container = QFrame()
        legend_container.setFixedHeight(60)
        legend_layout = QHBoxLayout(legend_container)
        legend_layout.setContentsMargins(0, 10, 0, 10)
        legend_layout.setSpacing(12)
        
        legend1 = QLabel("Used Above 45% HP target\nAtaca acima de 45% HP do target")
        legend1.setStyleSheet("color: #9390DB; font-weight: bold; font-size: 14px; font-family: Consolas")
        legend1.setWordWrap(True)
        legend1.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        legend2 = QLabel("Used Below 45% HP target\nAtaca abaixo de 45% HP do target")
        legend2.setStyleSheet("color: #FF1493; font-weight: bold; font-size: 14px; font-family: Consolas")
        legend2.setWordWrap(True)
        legend2.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        legend_layout.addWidget(legend1)
        legend_layout.addWidget(legend2)
        main_layout.addWidget(legend_container)

        main_layout.addItem(QSpacerItem(20, 10, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum))

        # Layout para os rótulos e entradas (duas colunas)
        keys_list = list(self.keys_data.keys())
        num_keys = len(keys_list)
        keys_per_column = (num_keys + 1) // 2

        columns_layout = QHBoxLayout()
        label_column1 = QVBoxLayout()
        input_column1 = QVBoxLayout()
        label_column2 = QVBoxLayout()
        input_column2 = QVBoxLayout()

        for i, key_name in enumerate(keys_list):
            label = QLabel(f"{key_name.capitalize().replace('_', ' ')}:")
            label.setFixedHeight(24)
            label.setStyleSheet(self.get_label_style(key_name))
            input_field = QLineEdit(str(self.keys_data[key_name]))
            input_field.setFixedHeight(24)
            input_field.setMaximumWidth(70)
            # Conectar para salvar automaticamente quando o texto mudar
            input_field.textChanged.connect(lambda text, key=key_name: self.auto_save_key(key, text))
            self.keys_data[key_name] = input_field
            if i < keys_per_column:
                label_column1.addWidget(label)
                input_column1.addWidget(input_field)
            else:
                label_column2.addWidget(label)
                input_column2.addWidget(input_field)

        columns_layout.addLayout(label_column1)
        columns_layout.addLayout(input_column1)
        columns_layout.addItem(QSpacerItem(80, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum))
        columns_layout.addLayout(label_column2)
        columns_layout.addLayout(input_column2)
        main_layout.addLayout(columns_layout)

        main_layout.addItem(QSpacerItem(20, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum))

        # Botões
        btn_layout = QHBoxLayout()
        btn_layout.addItem(QSpacerItem(20, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum))
        save_btn = QPushButton("Salvar")
        save_btn.clicked.connect(self.save_keys)
        close_btn = QPushButton("Fechar")
        close_btn.clicked.connect(self.accept)
        btn_layout.addWidget(save_btn)
        btn_layout.addWidget(close_btn)
        main_layout.addLayout(btn_layout)

    def load_keys_data(self):
        """Carrega dados das teclas do arquivo characters/keys.json"""
        import os
        try:
            # Garantir que o diretório existe
            os.makedirs("characters", exist_ok=True)
            
            # Tentar carregar de characters/keys.json
            with open('characters/keys.json', 'r', encoding='utf-8') as file:
                return json.load(file)
        except Exception:
            # Se não existir, criar com valores padrão
            default_keys = {
                "SKILL_1": "5",
                "SKILL_2": "2",
                "SKILL_3": "3",
                "SKILL_4": "1",
                "SKILL_5": "3",
                "SKILL_6": "4",
                "HEALING_SPELL": "F2",
                "CURE_SPELL": "F3",
                "SUN_NEEDLE": "F4",
                "SIN_LURE": "3",
                "SIN_AOE": "6",
                "SIN_STUN": "4",
                "NEXT_TARGET": "TAB",
                "HIDE_PLAYERS": "F12",
                "SELECT_YOURSELF": "F1",
                "INVENTORY": "I",
                "FRIENDS": "F",
                "MAP": "M",
                "FOLLOW": "P",
                "MOUNT": "SPACE",
                "SIT": "8",
                "PET_FOOD": "0",
                "BUFF_1": "9",
                "BUFF_2": "9",
                "POTION_HP": "F5",
                "POTION_MP": "F6",
                "BATTLE_POTION_HP": "F7",
                "BATTLE_POTION_MP": "F8"
            }
            # Salvar valores padrão
            self.save_keys_data(default_keys)
            return default_keys

    def save_keys_data(self, data):
        """Salva dados das teclas no arquivo characters/keys.json"""
        import os
        try:
            # Garantir que o diretório existe
            os.makedirs("characters", exist_ok=True)
            
            with open('characters/keys.json', 'w', encoding='utf-8') as file:
                json.dump(data, file, ensure_ascii=False, indent=4)
        except Exception as e:
            print(f"Erro ao salvar keys.json: {e}")

    def auto_save_key(self, key, value):
        """Salva automaticamente quando uma tecla é alterada"""
        # Criar um dicionário temporário com os valores atuais
        current_data = {}
        for k, field in self.keys_data.items():
            if k == key:
                current_data[k] = value
            else:
                current_data[k] = field.text()
        self.save_keys_data(current_data)

    def save_keys(self):
        """Salva as teclas configuradas"""
        data = {key: field.text() for key, field in self.keys_data.items()}
        self.save_keys_data(data)
        self.accept()

    def get_label_style(self, key_name):
        if key_name in ["SKILL_1", "SKILL_2", "SKILL_3"]:
            return "color: #9390DB; font-weight: bold; font-size: 18px; font-family: Consolas"
        elif key_name in ["SKILL_4", "SKILL_5", "SKILL_6"]:
            return "color: #FF1493; font-weight: bold; font-size: 18px; font-family: Consolas"
        elif key_name in ["HEALING_SPELL", "CURE_SPELL", "SUN_NEEDLE"]:
            return "color: #00FA9A; font-weight: bold; font-size: 18px; font-family: Consolas"
        elif key_name in ["SIN_LURE", "SIN_AOE", "SIN_STUN"]:
            return "color: #FF4500; font-weight: bold; font-size: 18px; font-family: Consolas"
        else:
            return "font-weight: bold; font-size: 18px; font-family: Consolas"