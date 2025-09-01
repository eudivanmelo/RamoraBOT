from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                             QPushButton, QLineEdit, QSlider, QSpacerItem, 
                             QSizePolicy, QCheckBox, QScrollArea, QWidget)
from PyQt6.QtCore import Qt
from utils import load_stylesheet

class SellItemsConfigDialog(QDialog):
    def __init__(self, parent=None, config=None):
        super().__init__(parent)
        
        # Configurações padrão baseadas no main.py
        self.default_config = {
            'npc_name': 'Npc Name Here',
            'npc_coords': '0,0',
            'return_charm_enabled': False,
            'return_charm_shortcut': 'F9',
            'mount_enabled': False,
            'max_items': 30,
            'initial_slot': '0,0',
            'npc_talk': '0,0',
            'sell_item_coords': '0,0',
            'city_coords': '0,0',
            'surrounds': '0,0',
            'surr_input': '0,0',
            'surr_close': '0,0',
            'first_link': '0,0',
            'sell_button': '0,0'
        }
        
        # Aplicar configuração fornecida ou usar padrão
        self.config = config if config else self.default_config.copy()
        
        self.setWindowTitle("Configuração do Sistema de Venda")
        self.setModal(True)
        self.setFixedSize(700, 600)
        
        # Aplicar estilo
        self.setStyleSheet(load_stylesheet("distance_dialog.qss"))
        
        # Estilos específicos do main.py
        self.button_style = """
                QPushButton {
                    border: 2px solid #696969;
                    border-radius: 4px;
                    padding: 2px 2px;
                    font-size: 12px;
                    font-weight: bold;
                    text-align: center;
                }

                QPushButton:hover {
                    background-color: #415fa1;
                    border-color: #696969;
                }

                QPushButton:pressed {
                    background-color: #F4A460;
                    border-color: #696969;
                    color: #d4d4d4;
                }"""

        self.checkbox_style = """
            QCheckBox {
                font-family: Consolas;
                font-size: 16px;
                spacing: 2px;
            }

            QCheckBox::indicator {
                width: 20px;
                height: 20px;
            }

            QCheckBox::indicator:checked {
                image: url(Images/misc/check-on.svg);
            }

            QCheckBox::indicator:unchecked {
                image: url(Images/misc/check-off.svg);
            }
        """
        
        self._setup_ui()
        
    def _setup_ui(self):
        """Configura a interface do diálogo"""
        layout = QVBoxLayout(self)
        layout.setSpacing(12)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Título
        title_label = QLabel("Configurações de Venda de Items")
        title_label.setObjectName("DialogTitle")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title_label)
        
        # Scroll area para comportar todo o conteúdo
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        
        scroll_widget = QWidget()
        scroll_layout = QVBoxLayout(scroll_widget)
        scroll_layout.setSpacing(16)
        
        # NPC Info Layout
        npc_info_layout = QHBoxLayout()
        
        self.get_npc_info = QPushButton("Get NPC Info")
        self.get_npc_info.setStyleSheet(self.button_style)
        self.get_npc_info.setFixedWidth(100)
        
        npc_name_label = QLabel("Name:")
        npc_name_label.setStyleSheet("font-weight: bold; font-size: 14px; font-family: Consolas; color: #cccccc;")
        self.npc_name_input = QLineEdit(self.config.get('npc_name', 'Npc Name Here'))
        self.npc_name_input.setStyleSheet("font-size: 14px; font-family: Consolas; background-color: #2d2d30; border: 1px solid #3c3c3c; color: #cccccc; padding: 4px;")
        self.npc_name_input.setFixedWidth(200)
        self.npc_name_input.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        npc_coords_label = QLabel("Coords:")
        npc_coords_label.setStyleSheet("font-weight: bold; font-size: 14px; font-family: Consolas; color: #cccccc;")
        self.npc_coords_input = QLineEdit(self.config.get('npc_coords', '0,0'))
        self.npc_coords_input.setStyleSheet("font-size: 14px; font-family: Consolas; background-color: #2d2d30; border: 1px solid #3c3c3c; color: #cccccc; padding: 4px;")
        self.npc_coords_input.setFixedWidth(100)
        self.npc_coords_input.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        npc_info_layout.addWidget(self.get_npc_info)
        npc_info_layout.addWidget(npc_name_label)
        npc_info_layout.addWidget(self.npc_name_input)
        npc_info_layout.addItem(QSpacerItem(20, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum))
        npc_info_layout.addWidget(npc_coords_label)
        npc_info_layout.addWidget(self.npc_coords_input)
        npc_info_layout.addItem(QSpacerItem(20, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum))
        
        scroll_layout.addLayout(npc_info_layout)
        
        # Return Charm Layout
        return_charm_layout = QHBoxLayout()
        
        self.return_charm_checkbox = QCheckBox()
        self.return_charm_checkbox.setStyleSheet(self.checkbox_style)
        self.return_charm_checkbox.setChecked(self.config.get('return_charm_enabled', False))
        
        return_charm_label = QLabel("Teleport Stone/Return Charm.")
        return_charm_label.setStyleSheet("font-weight: bold; font-size: 16px; font-family: Consolas; color: #cccccc;")
        
        return_charm_shortcut_label = QLabel("Shortcut:")
        return_charm_shortcut_label.setStyleSheet("font-weight: bold; font-size: 16px; font-family: Consolas; color: #cccccc;")
        
        self.return_charm_shortcut_input = QLineEdit(self.config.get('return_charm_shortcut', 'F9'))
        self.return_charm_shortcut_input.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.return_charm_shortcut_input.setFixedSize(60, 24)
        self.return_charm_shortcut_input.setStyleSheet("font-size: 18px; font-family: Consolas; background-color: #2d2d30; border: 1px solid #3c3c3c; color: #cccccc;")
        
        return_charm_layout.addWidget(self.return_charm_checkbox)
        return_charm_layout.addWidget(return_charm_label)
        return_charm_layout.addItem(QSpacerItem(20, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum))
        return_charm_layout.addWidget(return_charm_shortcut_label)
        return_charm_layout.addWidget(self.return_charm_shortcut_input)
        return_charm_layout.addItem(QSpacerItem(20, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum))
        
        scroll_layout.addLayout(return_charm_layout)
        
        # Mount Layout
        mount_layout = QHBoxLayout()
        self.mount_checkbox = QCheckBox()
        self.mount_checkbox.setStyleSheet(self.checkbox_style)
        self.mount_checkbox.setChecked(self.config.get('mount_enabled', False))
        
        mount_label = QLabel("Use Mount.")
        mount_label.setStyleSheet("font-weight: bold; font-size: 16px; font-family: Consolas; color: #cccccc;")
        
        mount_layout.addWidget(self.mount_checkbox)
        mount_layout.addWidget(mount_label)
        mount_layout.addItem(QSpacerItem(20, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum))
        
        scroll_layout.addLayout(mount_layout)
        
        # Max Items Slider
        max_items_layout = QHBoxLayout()
        self.max_items_label = QLabel(f"Set Bag Max items: {self.config.get('max_items', 30)}")
        self.max_items_label.setStyleSheet("font-weight: bold; font-size: 16px; font-family: Consolas; color: #cccccc;")
        
        self.max_items_slider = QSlider(Qt.Orientation.Horizontal)
        self.max_items_slider.setRange(1, 60)
        self.max_items_slider.setValue(self.config.get('max_items', 30))
        self.max_items_slider.setFixedWidth(150)
        self.max_items_slider.setTickPosition(QSlider.TickPosition.TicksBelow)
        self.max_items_slider.setTickInterval(1)
        self.max_items_slider.valueChanged.connect(self._update_max_items_label)
        
        max_items_layout.addWidget(self.max_items_label)
        max_items_layout.addWidget(self.max_items_slider)
        max_items_layout.addItem(QSpacerItem(150, 20, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding))
        
        scroll_layout.addLayout(max_items_layout)
        
        # Coordenadas - seguindo exatamente a ordem do main.py
        coords_data = [
            ("Surrounds:", "surrounds", "0,0"),
            ("Surr Input:", "surr_input", "0,0"),
            ("First Link:", "first_link", "0,0"),
            ("Surr Close:", "surr_close", "0,0"),
            ("Npc Talk:", "npc_talk", "0,0"),
            ("Sell Item:", "sell_item_coords", "0,0"),
            ("Initial Slot:", "initial_slot", "0,0"),
            ("Sell Button:", "sell_button", "0,0"),
            ("Back to City:", "city_coords", "0,0")
        ]
        
        self.coord_inputs = {}
        
        for label_text, key, default_value in coords_data:
            coord_layout = QHBoxLayout()
            
            coord_label = QLabel(label_text)
            coord_label.setStyleSheet("font-weight: bold; font-size: 16px; font-family: Consolas; color: #cccccc;")
            
            coord_input = QLineEdit(self.config.get(key, default_value))
            coord_input.setAlignment(Qt.AlignmentFlag.AlignCenter)
            coord_input.setFixedSize(90, 24)
            coord_input.setStyleSheet("font-size: 18px; font-family: Consolas; background-color: #2d2d30; border: 1px solid #3c3c3c; color: #cccccc;")
            
            self.coord_inputs[key] = coord_input
            
            coord_layout.addWidget(coord_label)
            coord_layout.addWidget(coord_input)
            coord_layout.addItem(QSpacerItem(200, 20, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding))
            
            scroll_layout.addLayout(coord_layout)
        
        # Get Coords Button
        coords_button_layout = QHBoxLayout()
        self.get_coords_button = QPushButton("Get Coords")
        self.get_coords_button.setStyleSheet(self.button_style)
        self.get_coords_button.setFixedSize(90, 24)
        
        coords_button_layout.addItem(QSpacerItem(120, 20, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding))
        coords_button_layout.addWidget(self.get_coords_button)
        coords_button_layout.addItem(QSpacerItem(78, 20, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding))
        
        scroll_layout.addLayout(coords_button_layout)
        
        scroll_area.setWidget(scroll_widget)
        layout.addWidget(scroll_area)
        
        # Botões
        buttons_layout = QHBoxLayout()
        buttons_layout.setSpacing(12)
        
        cancel_button = QPushButton("Cancelar")
        cancel_button.setObjectName("DialogCancelButton")
        cancel_button.clicked.connect(self.reject)
        buttons_layout.addWidget(cancel_button)
        
        buttons_layout.addItem(QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum))
        
        ok_button = QPushButton("OK")
        ok_button.setObjectName("DialogOkButton")
        ok_button.clicked.connect(self.accept)
        ok_button.setDefault(True)
        buttons_layout.addWidget(ok_button)
        
        layout.addLayout(buttons_layout)
    
    def _update_max_items_label(self):
        """Atualiza o label do máximo de items"""
        value = self.max_items_slider.value()
        self.max_items_label.setText(f"Set Bag Max items: {value}")
    
    def get_config(self):
        """Retorna a configuração de venda"""
        config = {
            'npc_name': self.npc_name_input.text(),
            'npc_coords': self.npc_coords_input.text(),
            'return_charm_enabled': self.return_charm_checkbox.isChecked(),
            'return_charm_shortcut': self.return_charm_shortcut_input.text(),
            'mount_enabled': self.mount_checkbox.isChecked(),
            'max_items': self.max_items_slider.value()
        }
        
        # Adicionar todas as coordenadas
        for key, input_widget in self.coord_inputs.items():
            config[key] = input_widget.text()
        
        return config
    
    @staticmethod
    def get_sell_config(parent=None, config=None):
        """Método estático para facilitar o uso do diálogo"""
        dialog = SellItemsConfigDialog(parent, config)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            return dialog.get_config(), True
        return config if config else dialog.default_config, False
