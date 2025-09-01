from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                             QPushButton, QSlider, QSpacerItem, QSizePolicy)
from PyQt6.QtCore import Qt
from utils import load_stylesheet

class DistanceConfigDialog(QDialog):
    def __init__(self, parent=None, current_distance=25):
        super().__init__(parent)
        self.current_distance = current_distance
        self.result_distance = current_distance
        
        self.setWindowTitle("Configuração de Distância Máxima")
        self.setModal(True)
        self.setFixedSize(400, 200)
        
        # Aplicar estilo
        self.setStyleSheet(load_stylesheet("distance_dialog.qss"))
        
        self._setup_ui()
        
    def _setup_ui(self):
        """Configura a interface do diálogo"""
        layout = QVBoxLayout(self)
        layout.setSpacing(16)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Título
        title_label = QLabel("Configurar Distância Máxima")
        title_label.setObjectName("DialogTitle")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title_label)
        
        # Descrição
        description_label = QLabel("Defina a distância máxima em metros para o sistema de retorno automático:")
        description_label.setObjectName("DialogDescription")
        description_label.setWordWrap(True)
        layout.addWidget(description_label)
        
        # Container do slider
        slider_container = QVBoxLayout()
        slider_container.setSpacing(8)
        
        # Label do valor atual
        self.distance_label = QLabel(f"Distância: {self.current_distance} metros")
        self.distance_label.setObjectName("DialogValueLabel")
        self.distance_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        slider_container.addWidget(self.distance_label)
        
        # Slider
        self.distance_slider = QSlider(Qt.Orientation.Horizontal)
        self.distance_slider.setObjectName("DialogSlider")
        self.distance_slider.setRange(0, 50)
        self.distance_slider.setValue(self.current_distance)
        self.distance_slider.valueChanged.connect(self._update_distance_label)
        slider_container.addWidget(self.distance_slider)
        
        # Labels de min/max
        minmax_layout = QHBoxLayout()
        min_label = QLabel("0m")
        min_label.setObjectName("DialogMinMaxLabel")
        max_label = QLabel("50m")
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
    
    def _update_distance_label(self):
        """Atualiza o label com o valor do slider"""
        value = self.distance_slider.value()
        self.distance_label.setText(f"Distância: {value} metros")
        self.result_distance = value
    
    def get_distance(self):
        """Retorna a distância configurada"""
        return self.result_distance
    
    @staticmethod
    def get_distance_config(parent=None, current_distance=25):
        """Método estático para facilitar o uso do diálogo"""
        dialog = DistanceConfigDialog(parent, current_distance)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            return dialog.get_distance(), True
        return current_distance, False
