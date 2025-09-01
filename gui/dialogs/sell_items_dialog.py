from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                             QPushButton, QLineEdit, QSlider, QSpacerItem, 
                             QSizePolicy, QCheckBox, QScrollArea, QWidget, QMessageBox)
from PyQt6.QtCore import Qt
from utils import load_stylesheet
import time
from PIL import ImageGrab
from _ctypes import byref
from pynput import keyboard
from ctypes import windll, Structure, c_long

class POINT(Structure):
    _fields_ = [("x", c_long), ("y", c_long)]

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
        
        # Propriedades necessárias para funcionalidade completa
        self.pid = None
        self.pointers = None
        self.focused_input = None
        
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
        self.get_npc_info.clicked.connect(self.npc_info)
        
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
            
            # Conectar eventos de foco para captura de coordenadas
            coord_input.focusInEvent = lambda e, k=key: self.set_focused_input(k)
            
            coord_layout.addWidget(coord_label)
            coord_layout.addWidget(coord_input)
            coord_layout.addItem(QSpacerItem(200, 20, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding))
            
            scroll_layout.addLayout(coord_layout)
        
        # Get Coords Button
        coords_button_layout = QHBoxLayout()
        self.get_coords_button = QPushButton("Get Coords")
        self.get_coords_button.setStyleSheet(self.button_style)
        self.get_coords_button.setFixedSize(90, 24)
        self.get_coords_button.clicked.connect(self.get_coords_for_focused_input)
        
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
    
    def set_pid(self, pid):
        """Define o PID para funcionalidades que requerem acesso aos pointers"""
        self.pid = pid
        if pid:
            from pointers import Pointers
            self.pointers = Pointers(pid)
    
    def npc_info(self):
        """Obtém informações do NPC usando pointers"""
        if self.pid is None:
            QMessageBox.warning(self, "Aviso", "Selecione um personagem primeiro!")
            return

        try:
            pointer = self.pointers.get_sur_info()

            # Verifica se o retorno é um dicionário com as informações formatadas
            if isinstance(pointer, dict) and 'name' in pointer and 'coords' in pointer:
                self.npc_name_input.setText(pointer['name'])
                self.npc_coords_input.setText(pointer['coords'])
                QMessageBox.information(self, "Sucesso", f"Informações do NPC capturadas:\nNome: {pointer['name']}\nCoordenadas: {pointer['coords']}")
            else:
                QMessageBox.warning(self, "Erro", "Não foi possível obter informações do NPC")
        except Exception as e:
            QMessageBox.critical(self, "Erro", f"Erro ao obter informações do NPC: {e}")

    def set_focused_input(self, input_type):
        """Armazena qual campo de entrada está atualmente focado"""
        self.focused_input = input_type

    def get_coords_for_focused_input(self):
        """Captura coordenadas para o campo de entrada atualmente focado"""
        if self.focused_input:
            self.get_coordinates(self.focused_input)
        else:
            QMessageBox.information(self, "Informação", "Clique em um campo de coordenadas primeiro!")

    def get_coordinates(self, coord_type="surrounds"):
        """Captura a posição do mouse relativa à janela selecionada ao pressionar ESC"""
        if not self.pid:
            QMessageBox.warning(self, "Aviso", "Selecione um personagem primeiro!")
            return

        # Impede execução simultânea
        if getattr(self, "_get_coords_active", False):
            QMessageBox.warning(self, "Aviso", "Captura de coordenadas já ativa!")
            return

        # Define o campo de entrada com base no tipo de coordenada
        input_field = self.coord_inputs.get(coord_type)
        if not input_field:
            QMessageBox.warning(self, "Erro", f"Campo de coordenada '{coord_type}' não encontrado!")
            return

        # Ativa o flag de captura
        self._get_coords_active = True
        self._get_coords_cancelled = False

        try:
            # Encontra a janela usando o PID
            import win32gui
            import win32process
            
            def find_window_by_pid(pid):
                def enum_windows_proc(hwnd, lParam):
                    if win32gui.IsWindowVisible(hwnd):
                        _, found_pid = win32process.GetWindowThreadProcessId(hwnd)
                        if found_pid == pid:
                            lParam.append(hwnd)
                    return True
                
                windows = []
                win32gui.EnumWindows(enum_windows_proc, windows)
                return windows[0] if windows else None

            hwnd = find_window_by_pid(self.pid)
            if not hwnd:
                QMessageBox.warning(self, "Erro", "Janela do jogo não encontrada!")
                return

            QMessageBox.information(self, "Capturar Coordenadas", 
                                   f"Pressione ESC sobre a posição desejada para capturar as coordenadas de '{coord_type}'.\n\n"
                                   "A janela do jogo deve estar visível.")

            # Configura o listener do teclado
            def on_key_press(key):
                if key == keyboard.Key.esc:
                    if not self._get_coords_cancelled:
                        # Captura a posição do mouse
                        pt = POINT()
                        windll.user32.GetCursorPos(byref(pt))
                        
                        # Converte para coordenadas relativas à janela
                        import win32gui
                        window_rect = win32gui.GetWindowRect(hwnd)
                        relative_x = pt.x - window_rect[0]
                        relative_y = pt.y - window_rect[1]
                        
                        # Atualiza o campo de entrada
                        input_field.setText(f"{relative_x},{relative_y}")
                        
                        QMessageBox.information(self, "Sucesso", 
                                              f"Coordenadas capturadas para '{coord_type}': {relative_x},{relative_y}")
                    
                    # Para o listener
                    return False
                return True

            # Inicia o listener
            listener = keyboard.Listener(on_press=on_key_press)
            listener.start()
            listener.join()  # Aguarda até o listener ser interrompido

        except Exception as e:
            QMessageBox.critical(self, "Erro", f"Erro durante a captura de coordenadas: {e}")

        finally:
            # Limpa os flags
            self._get_coords_active = False

    @staticmethod
    def get_sell_config(parent=None, config=None):
        """Método estático para facilitar o uso do diálogo"""
        dialog = SellItemsConfigDialog(parent, config)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            return dialog.get_config(), True
        return config if config else dialog.default_config, False
