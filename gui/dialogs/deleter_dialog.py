from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                             QPushButton, QSlider, QSpacerItem, QSizePolicy)
from PyQt6.QtCore import Qt
from utils import load_stylesheet

class DeleterConfigDialog(QDialog):
    def __init__(self, parent=None, current_delay=30):
        super().__init__(parent)
        self.current_delay = current_delay
        self.result_delay = current_delay
        
        self.setWindowTitle("Configuração do Sistema de Deletar")
        self.setModal(True)
        self.setFixedSize(450, 200)
        
        # Aplicar estilo
        self.setStyleSheet(load_stylesheet("distance_dialog.qss"))
        
        self._setup_ui()
        
    def _setup_ui(self):
        """Configura a interface do diálogo"""
        layout = QVBoxLayout(self)
        layout.setSpacing(16)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Título
        title_label = QLabel("Configurar Sistema de Deletar Items")
        title_label.setObjectName("DialogTitle")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title_label)
        
        # Descrição
        description_label = QLabel("Configure o tempo entre execuções do sistema de deletar items:")
        description_label.setObjectName("DialogDescription")
        description_label.setWordWrap(True)
        layout.addWidget(description_label)
        
        # Container do slider
        slider_container = QVBoxLayout()
        slider_container.setSpacing(8)
        
        # Label do valor atual
        self.delay_label = QLabel(f"Intervalo: {self.current_delay} segundos")
        self.delay_label.setObjectName("DialogValueLabel")
        self.delay_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        slider_container.addWidget(self.delay_label)
        
        # Slider
        self.delay_slider = QSlider(Qt.Orientation.Horizontal)
        self.delay_slider.setObjectName("DialogSlider")
        self.delay_slider.setRange(10, 300)
        self.delay_slider.setValue(self.current_delay)
        self.delay_slider.valueChanged.connect(self._update_delay_label)
        slider_container.addWidget(self.delay_slider)
        
        # Labels de min/max
        minmax_layout = QHBoxLayout()
        min_label = QLabel("10s")
        min_label.setObjectName("DialogMinMaxLabel")
        max_label = QLabel("300s (5min)")
        max_label.setObjectName("DialogMinMaxLabel")
        
        minmax_layout.addWidget(min_label)
        minmax_layout.addItem(QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum))
        minmax_layout.addWidget(max_label)
        
        slider_container.addLayout(minmax_layout)
        layout.addLayout(slider_container)
        
        # Spacer
        layout.addItem(QSpacerItem(20, 20, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding))
        
        # Botões
        buttons_layout = QHBoxLayout()
        buttons_layout.setSpacing(12)
        
        # Botão Cancelar
        cancel_button = QPushButton("Cancelar")
        cancel_button.setObjectName("DialogCancelButton")
        cancel_button.clicked.connect(self.reject)
        buttons_layout.addWidget(cancel_button)
        
        # Spacer
        buttons_layout.addItem(QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum))
        
        # Botão OK
        ok_button = QPushButton("OK")
        ok_button.setObjectName("DialogOkButton")
        ok_button.clicked.connect(self.accept)
        ok_button.setDefault(True)
        buttons_layout.addWidget(ok_button)
        
        layout.addLayout(buttons_layout)
    
    def _update_delay_label(self):
        """Atualiza o label com o valor do slider"""
        value = self.delay_slider.value()
        self.delay_label.setText(f"Intervalo: {value} segundos")
        self.result_delay = value
    
    def accept(self):
        """Salva os valores ao aceitar"""
        self.result_delay = self.delay_slider.value()
        super().accept()
    
    def get_delay(self):
        """Retorna o delay configurado"""
        return self.result_delay
    
    @staticmethod
    def get_deleter_config(parent=None, current_delay=30):
        """Método estático para facilitar o uso do diálogo"""
        dialog = DeleterConfigDialog(parent, current_delay)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            return dialog.get_delay(), True
        return current_delay, False
