from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                             QPushButton, QLineEdit, QDialogButtonBox, QSpacerItem, QSizePolicy)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QIcon
from utils.tools import load_svg_icon_path, load_stylesheet

class SpotFarmConfigDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Configurações de Spot Farm")
        self.setModal(True)
        self.setFixedSize(420, 280)
        
        # Aplicar estilo
        try:
            self.setStyleSheet(load_stylesheet("spot_farm_dialog.qss"))
        except:
            pass
        
        # Layout principal
        main_layout = QVBoxLayout(self)
        main_layout.setSpacing(16)
        main_layout.setContentsMargins(20, 20, 20, 16)
        
        # Seção de coordenadas
        coords_group = QVBoxLayout()
        coords_group.setSpacing(8)
        
        coords_label = QLabel("Coordenadas do Spot Farm:")
        coords_label.setObjectName("DialogFieldLabel")
        coords_group.addWidget(coords_label)
        
        # Layout horizontal para input e botão de coordenadas
        coords_input_layout = QHBoxLayout()
        coords_input_layout.setSpacing(8)
        
        self.spot_farm_input = QLineEdit()
        self.spot_farm_input.setPlaceholderText("Ex: 59,83")
        coords_input_layout.addWidget(self.spot_farm_input)
        
        # Botão Get Coords apenas com ícone
        self.get_coords_button = QPushButton()
        self.get_coords_button.setObjectName("IconButton")
        self.get_coords_button.setToolTip("Capturar coordenadas (ESC)")
        try:
            location_icon_path = load_svg_icon_path("location.svg")
            self.get_coords_button.setIcon(QIcon(location_icon_path))
        except:
            self.get_coords_button.setText("📍")
        coords_input_layout.addWidget(self.get_coords_button)
        
        coords_group.addLayout(coords_input_layout)
        main_layout.addLayout(coords_group)
        
        # Espaçador entre seções
        main_layout.addItem(QSpacerItem(20, 8, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Fixed))
        
        # Seção de imagem
        image_group = QVBoxLayout()
        image_group.setSpacing(8)
        
        image_label = QLabel("Nome da Imagem:")
        image_label.setObjectName("DialogFieldLabel")
        image_group.addWidget(image_label)
        
        self.image_name_input = QLineEdit()
        self.image_name_input.setPlaceholderText("Nome do arquivo")
        image_group.addWidget(self.image_name_input)
        
        main_layout.addLayout(image_group)
        
        # Espaçador antes dos botões
        main_layout.addItem(QSpacerItem(20, 12, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Fixed))
        
        # Botões de ação
        actions_layout = QHBoxLayout()
        actions_layout.setSpacing(12)
        
        self.spot_test_button = QPushButton("Testar Spot")
        self.spot_test_button.setToolTip("Testa as coordenadas")
        actions_layout.addWidget(self.spot_test_button)
        
        self.get_image_button = QPushButton("Capturar Imagem")
        self.get_image_button.setToolTip("Captura área da tela")
        actions_layout.addWidget(self.get_image_button)
        
        main_layout.addLayout(actions_layout)
        
        # Espaçador flexível antes dos botões do diálogo
        main_layout.addItem(QSpacerItem(20, 20, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding))
        
        # Botões de diálogo
        button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        button_box.accepted.connect(self.accept)
        button_box.rejected.connect(self.reject)
        main_layout.addWidget(button_box)
        
        # Variáveis para controle
        self.parent_widget = parent
    
    def get_spot_farm_config(self):
        """Retorna a configuração atual do spot farm"""
        return {
            'spot_farm': self.spot_farm_input.text(),
            'image_name': self.image_name_input.text()
        }
    
    def set_spot_farm_config(self, config):
        """Define a configuração do spot farm"""
        if config:
            self.spot_farm_input.setText(config.get('spot_farm', ''))
            self.image_name_input.setText(config.get('image_name', ''))
    
    @staticmethod
    def get_spot_config(parent=None, current_config=None):
        """Método estático para obter configuração de spot farm"""
        dialog = SpotFarmConfigDialog(parent)
        
        if current_config:
            dialog.set_spot_farm_config(current_config)
            
        # Conectar os botões às funções do parent se disponível
        if parent and hasattr(parent, 'get_cords'):
            dialog.get_coords_button.clicked.connect(lambda: parent.get_cords())
        if parent and hasattr(parent, 'spot_farm_test'):
            dialog.spot_test_button.clicked.connect(lambda: parent.spot_farm_test())
        if parent and hasattr(parent, 'image_create'):
            # Função wrapper que pega o texto do input
            def create_image_with_name():
                image_name = dialog.image_name_input.text().strip()
                if hasattr(parent, 'image_create'):
                    # Se o parent tem o método image_create personalizado que aceita nome
                    try:
                        return parent.image_create(image_name)
                    except TypeError:
                        # Se não aceita parâmetro, usar o original
                        return parent.image_create()
                        
            dialog.get_image_button.clicked.connect(create_image_with_name)
        
        result = dialog.exec()
        if result == QDialog.DialogCode.Accepted:
            return dialog.get_spot_farm_config(), True
        return None, False
