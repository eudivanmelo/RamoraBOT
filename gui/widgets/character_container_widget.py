from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QPushButton, QProgressBar, QComboBox,
                             QSlider, QCheckBox, QLineEdit, QFrame, QSizePolicy,
                             QSpacerItem, QApplication, QMessageBox)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QIcon
from utils import load_stylesheet, load_svg_icon_path
from gui.dialogs import DistanceConfigDialog, DeleterConfigDialog, SellItemsConfigDialog, SpotFarmConfigDialog
from PIL import ImageGrab
from _ctypes import byref
from pynput import keyboard
import ctypes
from ctypes import windll, Structure, c_long
import json
import os
import time
import win32gui
import win32process
from mouse import left, right
from pointers import Pointers

class POINT(Structure):
    _fields_ = [("x", c_long), ("y", c_long)]

class CharacterContainerWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        
        # Propriedades principais
        self.main_window = parent
        self.player_data = None
        self.pid = None
        self.pointers = None
        self.char_name = "Selecione um Personagem"
        self.unlock = False
        
        # Referencias para outras páginas (serão definidas pelo main)
        self.bc = None
        
        # Configurações do widget
        self.max_distance = 25
        self.deleter_delay = 30
        self.spot_farm_config = {
            'spot_farm': '',
            'image_name': ''
        }
        self.sell_items_config = {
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
        
        # Flags para controle de operações
        self._image_create_active = False
        self._image_create_cancelled = False
        self._get_cords_active = False
        self._get_cords_cancelled = False
        
        # Aplicar estilo
        self.setStyleSheet(load_stylesheet("character_container_widget.qss"))
        
        # Layout principal
        self._main_layout = QVBoxLayout(self)
        self._main_layout.setContentsMargins(8, 8, 8, 8)
        self._main_layout.setSpacing(12)
        self._main_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        
        self._setup_character_interface()
        
        # Timer para atualização das barras
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._update_bars)
        self.timer.start(1000)  # Atualiza a cada segundo
    
    def _setup_character_interface(self):
        """Configura a interface do personagem baseada na classe Home do main.py"""
        
        # Container principal com borda
        main_container = QWidget()
        main_container.setObjectName("CharacterInfoContainer")
        container_layout = QVBoxLayout(main_container)
        container_layout.setSpacing(8)
        
        # Primeira linha: Informações do Personagem + Configurações de Tipo
        first_row_layout = QHBoxLayout()
        first_row_layout.setSpacing(8)
        
        # Grupo 1: Informações do Personagem (lado esquerdo)
        self._create_character_info_group(first_row_layout)
        
        # Grupo 2: Configurações de Tipo (lado direito)
        self._create_type_config_group(first_row_layout)
        
        container_layout.addLayout(first_row_layout)
        
        # Segunda linha: Grupo A (configs principais) + Grupo B (checkboxes + botões)
        second_row_layout = QHBoxLayout()
        second_row_layout.setSpacing(8)
        
        # Grupo A: Container para Informações do Alvo e Batalha (lado esquerdo)
        group_a_layout = QVBoxLayout()
        group_a_layout.setSpacing(8)
        
        # Informações do Alvo
        self._create_target_info_group(group_a_layout)
        
        # Configurações de Batalha
        self._create_battle_config_group(group_a_layout)
        
        second_row_layout.addLayout(group_a_layout)
        
        # Grupo B: Checkboxes + Botões (lado direito)
        group_b_layout = QVBoxLayout()
        group_b_layout.setSpacing(8)
        
        # Checkboxes
        self._create_checkbox_group(group_b_layout)
        
        # Botões de ação
        self._create_action_buttons(group_b_layout)
        
        second_row_layout.addLayout(group_b_layout)
        
        container_layout.addLayout(second_row_layout)
        
        self._main_layout.addWidget(main_container)
    
    def _create_character_info_group(self, parent_layout):
        """Cria o grupo de informações do personagem"""
        # Frame do grupo
        info_frame = QFrame()
        info_frame.setObjectName("CharacterGroupFrame")
        info_frame.setFrameStyle(QFrame.Shape.Box)
        info_layout = QVBoxLayout(info_frame)
        info_layout.setSpacing(4)
        
        # Título do grupo
        group_title = QLabel("Informações do Personagem")
        group_title.setObjectName("CharacterGroupTitle")
        info_layout.addWidget(group_title)
        
        # Nome do personagem
        self.title_label = QLabel("Selecione um Personagem")
        self.title_label.setObjectName("CharacterNameTitle")
        self.title_label.setAlignment(Qt.AlignmentFlag.AlignLeft)
        info_layout.addWidget(self.title_label)
        
        # Level e XP em linha
        level_xp_layout = QHBoxLayout()
        
        self.level_label = QLabel("Nível: --")
        self.level_label.setObjectName("CharacterLevelLabel")
        level_xp_layout.addWidget(self.level_label)
        
        level_xp_layout.addStretch()
        
        self.xp_label = QLabel("XP: -- (---%)")
        self.xp_label.setObjectName("CharacterXPLabel")
        level_xp_layout.addWidget(self.xp_label)
        
        info_layout.addLayout(level_xp_layout)
        
        # Barras de HP e MP (mais compactas)
        self._create_status_bars_group(info_layout)
        
        # Definir tamanho fixo para o frame
        info_frame.setFixedWidth(390)
        info_frame.setMinimumHeight(150)  # Altura mínima para alinhamento
        info_frame.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        
        parent_layout.addWidget(info_frame)
    
    def _create_status_bars_group(self, parent_layout):
        """Cria as barras de HP e MP dentro do grupo de informações (compactas)"""
        # Barra de HP
        self.hp_bar = QProgressBar()
        self.hp_bar.setObjectName("CharacterHPBar")
        self.hp_bar.setMinimum(0)
        self.hp_bar.setMaximum(100)
        self.hp_bar.setValue(0)
        self.hp_bar.setFormat("HP: 0/0 (0%)")
        self.hp_bar.setFixedHeight(18)
        
        hp_layout = QHBoxLayout()
        hp_layout.addWidget(self.hp_bar)
        parent_layout.addLayout(hp_layout)
        
        # Barra de MP
        self.mp_bar = QProgressBar()
        self.mp_bar.setObjectName("CharacterMPBar")
        self.mp_bar.setMinimum(0)
        self.mp_bar.setMaximum(100)
        self.mp_bar.setValue(0)
        self.mp_bar.setFormat("MP: 0/0 (0%)")
        self.mp_bar.setFixedHeight(18)
        
        mp_layout = QHBoxLayout()
        mp_layout.addWidget(self.mp_bar)
        parent_layout.addLayout(mp_layout)
    
    def _create_type_config_group(self, parent_layout):
        """Cria o grupo de configurações de tipo"""
        # Frame do grupo
        type_frame = QFrame()
        type_frame.setObjectName("CharacterGroupFrame")
        type_frame.setFrameStyle(QFrame.Shape.Box)
        type_layout = QVBoxLayout(type_frame)
        type_layout.setSpacing(4)
        
        # Título do grupo
        group_title = QLabel("Configurações de Tipo")
        group_title.setObjectName("CharacterGroupTitle")
        type_layout.addWidget(group_title)
        
        # Classe do personagem
        class_layout = QVBoxLayout()
        class_label = QLabel("Tipo do Bot:")
        class_label.setObjectName("CharacterConfigLabel")
        class_layout.addWidget(class_label)
        
        self.char_class = QComboBox()
        self.char_class.setObjectName("CharacterComboBox")
        self.char_class.addItems(["Stamina", "Mana", "Sin Lure/AOE", "Fairy Heal", "Fairy Attack", "Fairy ATK/HEAL", "BC Farm"])
        self.char_class.currentTextChanged.connect(self._on_char_type_changed)
        class_layout.addWidget(self.char_class)
        
        type_layout.addLayout(class_layout)
        
        # Resolução
        resolution_layout = QVBoxLayout()
        resolution_label = QLabel("Resolução:")
        resolution_label.setObjectName("CharacterConfigLabel")
        resolution_layout.addWidget(resolution_label)
        
        self.resolution = QComboBox()
        self.resolution.setObjectName("CharacterComboBox")
        self.resolution.addItems(["800*600", "1024*768", "1280*720", "1280*800", "1920*1080"])
        resolution_layout.addWidget(self.resolution)
        
        type_layout.addLayout(resolution_layout)
        
        # Definir tamanho para ocupar o espaço restante e alinhar altura
        type_frame.setMinimumHeight(150)  # Altura mínima para alinhar com o grupo de informações
        type_frame.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        
        parent_layout.addWidget(type_frame)
    
    def _create_checkbox_group(self, parent_layout):
        """Cria o grupo de checkboxes de configuração"""
        # Frame do grupo
        checkbox_frame = QFrame()
        checkbox_frame.setObjectName("CharacterGroupFrame")
        checkbox_frame.setFrameStyle(QFrame.Shape.Box)
        checkbox_layout = QVBoxLayout(checkbox_frame)
        checkbox_layout.setSpacing(4)
        
        # Título do grupo
        group_title = QLabel("Configurações Gerais")
        group_title.setObjectName("CharacterGroupTitle")
        checkbox_layout.addWidget(group_title)
        
        # Todos os checkboxes em uma única coluna com espaçamento uniforme
        checkboxes_layout = QVBoxLayout()
        checkboxes_layout.setSpacing(6)
        
        # Função auxiliar para criar linha de checkbox com área reservada para botão
        def create_checkbox_line(checkbox, button=None):
            """Cria uma linha de checkbox com área reservada para botão (para simetria)"""
            line_layout = QHBoxLayout()
            line_layout.setSpacing(8)
            
            # Checkbox
            line_layout.addWidget(checkbox)
            
            # Spacer para empurrar o botão para a direita
            line_layout.addItem(QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum))
            
            # Área reservada para botão (sempre presente para manter simetria)
            if button:
                line_layout.addWidget(button)
            else:
                # Spacer invisível do mesmo tamanho do botão para manter alinhamento
                line_layout.addItem(QSpacerItem(24, 24, QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed))
            
            return line_layout
        
        # Distância Máxima (com botão de configuração)
        self.get_back_checkbox = QCheckBox("Distância Máxima")
        self.get_back_checkbox.setObjectName("CharacterCheckBox")
        self.get_back_checkbox.setChecked(True)
        
        max_distance_config_btn = QPushButton()
        max_distance_config_btn.setObjectName("CharacterConfigButton")
        max_distance_config_btn.setFixedSize(24, 24)
        max_distance_config_btn.setIcon(QIcon(load_svg_icon_path("settings.svg")))
        max_distance_config_btn.setToolTip("Configurar Distância Máxima")
        max_distance_config_btn.clicked.connect(self._open_distance_config)
        
        checkboxes_layout.addLayout(create_checkbox_line(self.get_back_checkbox, max_distance_config_btn))
        
        # Revive and Back (com botão de configuração do Spot Farm)
        self.revive_back_checkbox = QCheckBox("Revive and Back")
        self.revive_back_checkbox.setObjectName("CharacterCheckBox")
        self.revive_back_checkbox.setChecked(True)
        
        spot_farm_config_btn = QPushButton()
        spot_farm_config_btn.setObjectName("CharacterConfigButton")
        spot_farm_config_btn.setFixedSize(24, 24)
        spot_farm_config_btn.setIcon(QIcon(load_svg_icon_path("settings.svg")))
        spot_farm_config_btn.setToolTip("Configurar Spot Farm")
        spot_farm_config_btn.clicked.connect(self._open_spot_farm_config)
        
        checkboxes_layout.addLayout(create_checkbox_line(self.revive_back_checkbox, spot_farm_config_btn))
        
        # Deletar Items (com botão de configuração)
        self.deleter_checkbox = QCheckBox("Deletar Items")
        self.deleter_checkbox.setObjectName("CharacterCheckBox")
        self.deleter_checkbox.setChecked(True)
        
        deleter_config_btn = QPushButton()
        deleter_config_btn.setObjectName("CharacterConfigButton")
        deleter_config_btn.setFixedSize(24, 24)
        deleter_config_btn.setIcon(QIcon(load_svg_icon_path("settings.svg")))
        deleter_config_btn.setToolTip("Configurar Deletar Items")
        deleter_config_btn.clicked.connect(self._open_deleter_config)
        
        checkboxes_layout.addLayout(create_checkbox_line(self.deleter_checkbox, deleter_config_btn))
        
        # Pegar Item (sem botão de configuração)
        self.pickup_items_checkbox = QCheckBox("Pegar Item")
        self.pickup_items_checkbox.setObjectName("CharacterCheckBox")
        self.pickup_items_checkbox.setChecked(True)
        
        checkboxes_layout.addLayout(create_checkbox_line(self.pickup_items_checkbox))
        
        # Debug Auto Pick (sem botão de configuração)
        self.debug_ap_checkbox = QCheckBox("Debug Auto Pick")
        self.debug_ap_checkbox.setObjectName("CharacterCheckBox")
        self.debug_ap_checkbox.setChecked(False)
        
        checkboxes_layout.addLayout(create_checkbox_line(self.debug_ap_checkbox))
        
        # Seguir Líder (sem botão de configuração)
        self.follow_leader_checkbox = QCheckBox("Seguir Líder")
        self.follow_leader_checkbox.setObjectName("CharacterCheckBox")
        
        checkboxes_layout.addLayout(create_checkbox_line(self.follow_leader_checkbox))
        
        # Sin Spam (sem botão de configuração)
        self.sin_spam_checkbox = QCheckBox("Sin Spam")
        self.sin_spam_checkbox.setObjectName("CharacterCheckBox")
        
        checkboxes_layout.addLayout(create_checkbox_line(self.sin_spam_checkbox))
        
        # Kill Santa Mushroom (sem botão de configuração)
        self.kill_santa_checkbox = QCheckBox("Kill Santa Mushroom")
        self.kill_santa_checkbox.setObjectName("CharacterCheckBox")
        self.kill_santa_checkbox.setChecked(False)
        
        checkboxes_layout.addLayout(create_checkbox_line(self.kill_santa_checkbox))
        
        # Sell Items (com botão de configuração)
        self.sell_items_checkbox = QCheckBox("Sell Items")
        self.sell_items_checkbox.setObjectName("CharacterCheckBox")
        self.sell_items_checkbox.setChecked(True)
        
        sell_config_btn = QPushButton()
        sell_config_btn.setObjectName("CharacterConfigButton")
        sell_config_btn.setFixedSize(24, 24)
        sell_config_btn.setIcon(QIcon(load_svg_icon_path("settings.svg")))
        sell_config_btn.setToolTip("Configurar Sell Items")
        sell_config_btn.clicked.connect(self._open_sell_items_config)
        
        checkboxes_layout.addLayout(create_checkbox_line(self.sell_items_checkbox, sell_config_btn))

        checkbox_layout.addLayout(checkboxes_layout)
        
        # Definir política de tamanho para o frame
        checkbox_frame.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        
        parent_layout.addWidget(checkbox_frame)

    def _create_target_info_group(self, parent_layout):
        """Cria o grupo de informações do alvo (compacto, linha única)"""
        # Frame do grupo
        target_frame = QFrame()
        target_frame.setObjectName("CharacterGroupFrame")
        target_frame.setFrameStyle(QFrame.Shape.Box)
        target_layout = QVBoxLayout(target_frame)
        target_layout.setSpacing(8)
        
        # Título do grupo
        group_title = QLabel("Informações do Alvo")
        group_title.setObjectName("CharacterGroupTitle")
        target_layout.addWidget(group_title)
        
        # Primeira linha: Nome e Estado
        info_line_layout = QHBoxLayout()
        info_line_layout.setSpacing(16)
        
        # Nome do alvo
        self.target_name_label = QLabel("Nome: Nenhum alvo")
        self.target_name_label.setObjectName("CharacterValueLabel")
        info_line_layout.addWidget(self.target_name_label)
        
        # Spacer para separar nome e estado
        info_line_layout.addItem(QSpacerItem(20, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum))
        
        # Estado do alvo
        self.target_status_label = QLabel("Estado: --")
        self.target_status_label.setObjectName("CharacterValueLabel")
        info_line_layout.addWidget(self.target_status_label)
        
        target_layout.addLayout(info_line_layout)
        
        # Segunda linha: Barra de HP (100% da largura)
        self.target_hp_bar = QProgressBar()
        self.target_hp_bar.setObjectName("CharacterTargetHPBar")
        self.target_hp_bar.setMinimum(0)
        self.target_hp_bar.setMaximum(100)
        self.target_hp_bar.setValue(0)
        self.target_hp_bar.setFormat("HP do Alvo: 0%")
        self.target_hp_bar.setFixedHeight(20)
        target_layout.addWidget(self.target_hp_bar)
        
        # Definir altura fixa para o frame
        target_frame.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        
        parent_layout.addWidget(target_frame)
    
    def _create_battle_config_group(self, parent_layout):
        """Cria o grupo de configurações de batalha"""
        # Frame do grupo
        battle_frame = QFrame()
        battle_frame.setObjectName("CharacterGroupFrame")
        battle_frame.setFrameStyle(QFrame.Shape.Box)
        battle_layout = QVBoxLayout(battle_frame)
        battle_layout.setSpacing(12)
        
        # Título do grupo
        group_title = QLabel("Configurações de Batalha")
        group_title.setObjectName("CharacterGroupTitle")
        battle_layout.addWidget(group_title)
        
        # Layout principal em uma única coluna
        main_column_layout = QVBoxLayout()
        main_column_layout.setSpacing(8)
        
        # Low HP
        hp_layout = QHBoxLayout()
        self.low_hp_label = QLabel("Low HP: 40%")
        self.low_hp_label.setObjectName("CharacterValueLabel")
        hp_layout.addWidget(self.low_hp_label)
        hp_layout.addItem(QSpacerItem(20, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum))
        
        self.low_hp_slider = QSlider(Qt.Orientation.Horizontal)
        self.low_hp_slider.setObjectName("CharacterSlider")
        self.low_hp_slider.setRange(10, 100)
        self.low_hp_slider.setValue(40)
        self.low_hp_slider.valueChanged.connect(self._update_low_hp_label)
        hp_layout.addWidget(self.low_hp_slider)
        main_column_layout.addLayout(hp_layout)
        
        # Low MP
        mp_layout = QHBoxLayout()
        self.low_mp_label = QLabel("Low MP: 20%")
        self.low_mp_label.setObjectName("CharacterValueLabel")
        mp_layout.addWidget(self.low_mp_label)
        mp_layout.addItem(QSpacerItem(20, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum))
        
        self.low_mp_slider = QSlider(Qt.Orientation.Horizontal)
        self.low_mp_slider.setObjectName("CharacterSlider")
        self.low_mp_slider.setRange(10, 100)
        self.low_mp_slider.setValue(20)
        self.low_mp_slider.valueChanged.connect(self._update_low_mp_label)
        mp_layout.addWidget(self.low_mp_slider)
        main_column_layout.addLayout(mp_layout)
        
        # Low HP Battle
        hp_battle_layout = QHBoxLayout()
        self.low_hp_battle_label = QLabel("Low HP Battle: 30%")
        self.low_hp_battle_label.setObjectName("CharacterValueLabel")
        hp_battle_layout.addWidget(self.low_hp_battle_label)
        hp_battle_layout.addItem(QSpacerItem(20, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum))
        
        self.low_hp_battle_slider = QSlider(Qt.Orientation.Horizontal)
        self.low_hp_battle_slider.setObjectName("CharacterSlider")
        self.low_hp_battle_slider.setRange(10, 99)
        self.low_hp_battle_slider.setValue(30)
        self.low_hp_battle_slider.valueChanged.connect(self._update_low_hp_battle_label)
        hp_battle_layout.addWidget(self.low_hp_battle_slider)
        main_column_layout.addLayout(hp_battle_layout)
        
        # Low MP Battle
        mp_battle_layout = QHBoxLayout()
        self.low_mp_battle_label = QLabel("Low MP Battle: 25%")
        self.low_mp_battle_label.setObjectName("CharacterValueLabel")
        mp_battle_layout.addWidget(self.low_mp_battle_label)
        mp_battle_layout.addItem(QSpacerItem(20, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum))
        
        self.low_mp_battle_slider = QSlider(Qt.Orientation.Horizontal)
        self.low_mp_battle_slider.setObjectName("CharacterSlider")
        self.low_mp_battle_slider.setRange(10, 99)
        self.low_mp_battle_slider.setValue(25)
        self.low_mp_battle_slider.valueChanged.connect(self._update_low_mp_battle_label)
        mp_battle_layout.addWidget(self.low_mp_battle_slider)
        main_column_layout.addLayout(mp_battle_layout)
        
        # Lure Time
        lure_time_layout = QHBoxLayout()
        self.lure_time_label = QLabel("Lure Time: 3 sec")
        self.lure_time_label.setObjectName("CharacterValueLabel")
        lure_time_layout.addWidget(self.lure_time_label)
        lure_time_layout.addItem(QSpacerItem(20, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum))
        
        self.lure_time_slider = QSlider(Qt.Orientation.Horizontal)
        self.lure_time_slider.setObjectName("CharacterSlider")
        self.lure_time_slider.setRange(1, 10)
        self.lure_time_slider.setValue(3)
        self.lure_time_slider.valueChanged.connect(self._update_lure_time_label)
        lure_time_layout.addWidget(self.lure_time_slider)
        main_column_layout.addLayout(lure_time_layout)
        
        # Buff Delay
        buff_layout = QHBoxLayout()
        self.buff_delay_label = QLabel("Buff Delay: 300 sec")
        self.buff_delay_label.setObjectName("CharacterValueLabel")
        buff_layout.addWidget(self.buff_delay_label)
        buff_layout.addItem(QSpacerItem(20, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum))
        
        self.buff_delay_slider = QSlider(Qt.Orientation.Horizontal)
        self.buff_delay_slider.setObjectName("CharacterSlider")
        self.buff_delay_slider.setRange(10, 600)
        self.buff_delay_slider.setValue(300)
        self.buff_delay_slider.valueChanged.connect(self._update_buff_delay_label)
        buff_layout.addWidget(self.buff_delay_slider)
        main_column_layout.addLayout(buff_layout)
        
        # Pet Food Delay
        pet_layout = QHBoxLayout()
        self.pet_food_delay_label = QLabel("Pet Food Delay: 120 sec")
        self.pet_food_delay_label.setObjectName("CharacterValueLabel")
        pet_layout.addWidget(self.pet_food_delay_label)
        pet_layout.addItem(QSpacerItem(20, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum))
        
        self.pet_food_delay_slider = QSlider(Qt.Orientation.Horizontal)
        self.pet_food_delay_slider.setObjectName("CharacterSlider")
        self.pet_food_delay_slider.setRange(10, 300)
        self.pet_food_delay_slider.setValue(120)
        self.pet_food_delay_slider.valueChanged.connect(self._update_pet_food_delay_label)
        pet_layout.addWidget(self.pet_food_delay_slider)
        main_column_layout.addLayout(pet_layout)
        
        # Adicionar o layout principal ao frame
        battle_layout.addLayout(main_column_layout)
        
        # Definir política de tamanho para o frame
        battle_frame.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        
        parent_layout.addWidget(battle_frame)
    
    def _create_status_bars(self, parent_layout):
        """Cria as barras de HP e MP (método removido - integrado no grupo)"""
        pass
    
    def _create_basic_config_section(self, parent_layout):
        """Seção de configurações básicas (método removido - reorganizado em grupos)"""
        pass
    
    def _create_battle_config_section(self, parent_layout):
        """Seção de configurações de batalha (método removido - reorganizado em grupos)"""
        pass
    
    def _create_advanced_config_section(self, parent_layout):
        """Seção de configurações avançadas (método removido - reorganizado em grupos)"""
        pass
    
    def _create_action_buttons(self, parent_layout):
        """Cria os botões de ação organizados em duas linhas"""
        # Container principal para os botões
        buttons_container = QVBoxLayout()
        buttons_container.setSpacing(8)
        
        # Primeira linha: Start e Stop
        first_row = QHBoxLayout()
        first_row.setSpacing(12)
        
        # Botão Iniciar
        self.start_button = QPushButton("Iniciar")
        self.start_button.setObjectName("CharacterStartButton")
        try:
            play_icon_path = load_svg_icon_path("play.svg")
            self.start_button.setIcon(QIcon(play_icon_path))
        except:
            pass
        first_row.addWidget(self.start_button)
        
        # Botão Parar
        self.stop_button = QPushButton("Parar")
        self.stop_button.setObjectName("CharacterStopButton")
        try:
            stop_icon_path = load_svg_icon_path("stop.svg")
            self.stop_button.setIcon(QIcon(stop_icon_path))
        except:
            pass
        first_row.addWidget(self.stop_button)
        
        buttons_container.addLayout(first_row)
        
        # Segunda linha: Save
        second_row = QHBoxLayout()
        second_row.setSpacing(12)
        
        # Botão Save
        self.save_button = QPushButton("Save")
        self.save_button.setObjectName("CharacterSaveButton")
        self.save_button.clicked.connect(self.save_settings)
        second_row.addWidget(self.save_button)
        
        buttons_container.addLayout(second_row)
        
        # Terceira linha: Status do bot
        status_row = QHBoxLayout()
        status_row.setSpacing(12)
        
        # Label de status
        self.bot_status_label = QLabel("Status: Parado")
        self.bot_status_label.setObjectName("CharacterStatusLabel")
        self.bot_status_label.setStyleSheet("""
            QLabel#CharacterStatusLabel {
                color: #9ca3af;
                font-size: 12px;
                font-style: italic;
                font-family: Consolas, 'Segoe UI', Arial, sans-serif;
            }
        """)
        status_row.addWidget(self.bot_status_label)
        
        buttons_container.addLayout(status_row)
        
        parent_layout.addLayout(buttons_container)
    
    def update_bot_status(self, status):
        """Atualiza o status do bot"""
        if hasattr(self, 'bot_status_label'):
            self.bot_status_label.setText(f"Status: {status}")
    
    def set_player_data(self, player_data):
        """Define os dados do jogador para exibição (simplificado - não mais necessário)"""
        # Este método não é mais necessário já que obtemos dados diretamente via Pointers
        # Mantido para compatibilidade, mas não faz nada
        pass
    
    def set_pid(self, pid):
        """Define o PID do processo do personagem"""
        self.pid = pid
        # Aqui você pode inicializar conexões com o processo do jogo
    
    def set_target_info(self, target_name="", target_hp_percent=0, target_alive=True):
        """Atualiza as informações do alvo"""
        if target_name:
            self.target_name_label.setText(f"Nome: {target_name}")
            self.target_status_label.setText(f"Estado: {'Vivo' if target_alive else 'Morto'}")
            self.target_hp_bar.setValue(target_hp_percent)
            self.target_hp_bar.setFormat(f"HP do Alvo: {target_hp_percent}%")
        else:
            self.target_name_label.setText("Nome: Nenhum alvo")
            self.target_status_label.setText("Estado: --")
            self.target_hp_bar.setValue(0)
            self.target_hp_bar.setFormat("HP do Alvo: 0%")
    
    def _on_char_type_changed(self):
        """Callback quando o tipo de personagem muda"""
        self._update_mp_bar_visibility()
    
    def _update_mp_bar_visibility(self):
        """Atualiza a visibilidade da barra de MP baseada no tipo"""
        char_type = self.char_class.currentText().lower()
        is_stamina = "stamina" in char_type
        
        # Desabilitar barra de MP para personagens Stamina
        self.mp_bar.setEnabled(not is_stamina)
        if is_stamina:
            self.mp_bar.setValue(0)
            self.mp_bar.setFormat("MP: Não aplicável (Stamina)")
        else:
            self._update_bars()
    
    def _update_bars(self):
        """Atualiza as barras de HP e MP"""
        if self.pointers and self.pid:
            try:
                # Usar pointers para obter dados em tempo real (métodos corretos da classe Pointers)
                current_hp = self.pointers.get_hp()
                max_hp = self.pointers.get_max_hp()
                current_mp = self.pointers.get_mana()
                max_mp = self.pointers.get_max_mana()
                level = self.pointers.get_level()
                
                # Atualizar informações básicas
                self.level_label.setText(f"Nível: {level}")
                
                # Atualizar XP usando o novo método
                try:
                    current_xp = self.pointers.get_current_xp()
                    self.xp_label.setText(f"XP: {current_xp:,}")
                except Exception as xp_error:
                    self.xp_label.setText("XP: --")
                
                # Atualizar informações do alvo
                try:
                    if self.pointers.is_target_selected():
                        target_name = self.pointers.get_target_name()
                        if target_name:
                            self.target_name_label.setText(f"Nome: {target_name}")
                            
                            # Verificar estado do alvo
                            if self.pointers.is_target_dead():
                                self.target_status_label.setText("Estado: Morto")
                                self.target_hp_bar.setValue(0)
                                self.target_hp_bar.setFormat("HP: 0/-- (0%)")
                            else:
                                target_hp = self.pointers.target_hp()
                                if target_hp is not None and target_hp > 0:
                                    self.target_status_label.setText("Estado: Vivo")
                                    # Para a barra de HP do alvo, vamos usar um valor relativo
                                    # já que não temos o HP máximo do alvo
                                    self.target_hp_bar.setValue(min(100, max(0, target_hp // 10)))
                                    self.target_hp_bar.setFormat(f"HP: {target_hp}")
                                else:
                                    self.target_status_label.setText("Estado: --")
                                    self.target_hp_bar.setValue(0)
                                    self.target_hp_bar.setFormat("HP: --")
                        else:
                            self.target_name_label.setText("Nome: Nenhum alvo")
                            self.target_status_label.setText("Estado: --")
                            self.target_hp_bar.setValue(0)
                            self.target_hp_bar.setFormat("HP: --")
                    else:
                        self.target_name_label.setText("Nome: Nenhum alvo")
                        self.target_status_label.setText("Estado: --")
                        self.target_hp_bar.setValue(0)
                        self.target_hp_bar.setFormat("HP: --")
                except Exception as target_error:
                    print(f"Error updating target info: {target_error}")
                    self.target_name_label.setText("Nome: Erro")
                    self.target_status_label.setText("Estado: --")
                    self.target_hp_bar.setValue(0)
                    self.target_hp_bar.setFormat("HP: --")
                
                # Calcular porcentagens
                hp_percent = int((current_hp / max_hp) * 100) if max_hp > 0 else 0
                mp_percent = int((current_mp / max_mp) * 100) if max_mp > 0 else 0
                
                # Atualizar barra de HP
                self.hp_bar.setValue(hp_percent)
                self.hp_bar.setFormat(f"HP: {current_hp}/{max_hp} ({hp_percent}%)")
                
                # Atualizar barra de MP apenas se não for Stamina
                if self.mp_bar.isEnabled():
                    self.mp_bar.setValue(mp_percent)
                    self.mp_bar.setFormat(f"MP: {current_mp}/{max_mp} ({mp_percent}%)")
            except Exception as e:
                print(f"Error updating character stats: {e}")
                # Em caso de erro, manter valores padrão
                self.hp_bar.setValue(0)
                self.hp_bar.setFormat("HP: --/-- (--%)")
                if self.mp_bar.isEnabled():
                    self.mp_bar.setValue(0)
                    self.mp_bar.setFormat("MP: --/-- (--%)")
        else:
            self.hp_bar.setValue(0)
            self.hp_bar.setFormat("HP: 0/0 (0%)")
            if self.mp_bar.isEnabled():
                self.mp_bar.setValue(0)
                self.mp_bar.setFormat("MP: 0/0 (0%)")
    
    # Métodos para atualizar labels dos sliders
    def _update_low_hp_label(self):
        self.low_hp_label.setText(f"Low HP: {self.low_hp_slider.value()}%")
    
    def _update_low_mp_label(self):
        self.low_mp_label.setText(f"Low MP: {self.low_mp_slider.value()}%")
    
    def _update_low_hp_battle_label(self):
        self.low_hp_battle_label.setText(f"Low HP Battle: {self.low_hp_battle_slider.value()}%")
    
    def _update_low_mp_battle_label(self):
        self.low_mp_battle_label.setText(f"Low MP Battle: {self.low_mp_battle_slider.value()}%")
    
    def _update_lure_time_label(self):
        self.lure_time_label.setText(f"Lure Time: {self.lure_time_slider.value()} sec")
    
    def _update_buff_delay_label(self):
        self.buff_delay_label.setText(f"Buff Delay: {self.buff_delay_slider.value()} sec")
    
    def _update_pet_food_delay_label(self):
        self.pet_food_delay_label.setText(f"Pet Food Delay: {self.pet_food_delay_slider.value()} sec")
    
    def _open_distance_config(self):
        """Abre o diálogo de configuração de distância máxima"""
        distance, ok = DistanceConfigDialog.get_distance_config(self, self.max_distance)
        if ok:
            self.max_distance = distance
    
    def _open_deleter_config(self):
        """Abre o diálogo de configuração do deleter"""
        current_delay = getattr(self, 'deleter_delay', 30)
        delay, ok = DeleterConfigDialog.get_deleter_config(self, current_delay)
        if ok:
            self.deleter_delay = delay
    
    def _open_sell_items_config(self):
        """Abre o diálogo de configuração de venda de items"""
        current_config = getattr(self, 'sell_items_config', {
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
        })
        
        config, ok = SellItemsConfigDialog.get_sell_config(self, current_config)
        if ok:
            self.sell_items_config = config
    
    def _open_spot_farm_config(self):
        """Abre o diálogo de configuração de spot farm"""
        current_config = getattr(self, 'spot_farm_config', {
            'spot_farm': '',
            'image_name': ''
        })
        
        config, ok = SpotFarmConfigDialog.get_spot_config(self, current_config)
        if ok:
            self.spot_farm_config = config
    
    def get_max_distance(self):
        """Retorna a distância máxima configurada"""
        return self.max_distance
    
    def get_deleter_config(self):
        """Retorna a configuração do deleter"""
        return {
            'delay': getattr(self, 'deleter_delay', 30),
            'enabled': self.deleter_checkbox.isChecked()
        }
    
    def get_sell_items_config(self):
        """Retorna a configuração de venda de items"""
        return getattr(self, 'sell_items_config', {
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
        })
    
    def get_spot_farm_config(self):
        """Retorna a configuração de spot farm"""
        return getattr(self, 'spot_farm_config', {
            'spot_farm': '',
            'image_name': ''
        })
    
    # Métodos da classe Home original
    def hp_bar_percentage(self):
        """Calcula porcentagem de HP"""
        if self.pointers and self.pid:
            try:
                current_hp = self.pointers.get_current_hp()
                max_hp = self.pointers.get_max_hp()
                if max_hp > 0:
                    return int((current_hp / max_hp) * 100)
            except:
                pass
        return 0
    
    def update_hp_bar(self):
        """Método para atualizar a barra de HP"""
        if self.pointers and self.pid:
            try:
                current_hp = self.pointers.get_current_hp()
                max_hp = self.pointers.get_max_hp()
                hp_percent = self.hp_bar_percentage()
                self.hp_bar.setValue(hp_percent)
                self.hp_bar.setFormat(f"HP: {current_hp}/{max_hp} ({hp_percent}%)")
            except:
                self.hp_bar.setValue(0)
                self.hp_bar.setFormat("HP: 0/0 (0%)")
        else:
            self.hp_bar.setValue(0)
            self.hp_bar.setFormat("HP: 0/0 (0%)")
    
    def image_create(self):
        """Captura a posição do mouse e salva uma área como imagem BMP."""
        if self._image_create_active:
            print("Image capture is already underway.")
            if self.main_window and hasattr(self.main_window, 'footer'):
                self.main_window.footer.setText("Image capture is already underway.")
            QApplication.processEvents()
            return

        self._image_create_active = True
        self._image_create_cancelled = False

        try:
            # Usar o nome da imagem da configuração do spot farm
            image_name = self.spot_farm_config.get('image_name', '')

            if not image_name.strip():
                print("Canceled operation or invalid entry. Please configure image name in Spot Farm dialog.")
                if self.main_window and hasattr(self.main_window, 'footer'):
                    self.main_window.footer.setText("Please configure image name in Spot Farm dialog.")
                QApplication.processEvents()
                return

            image_name = image_name.strip()
            file_path = os.path.join("Images", "DELETE", f"{image_name}.bmp")
            os.makedirs(os.path.dirname(file_path), exist_ok=True)

            def on_press(key):
                """Handler para o pressionamento de teclas."""
                try:
                    if self._image_create_cancelled:
                        print("Image capture has been canceled.")
                        if self.main_window and hasattr(self.main_window, 'footer'):
                            self.main_window.footer.setText("Image capture has been canceled.")
                        return False

                    if key == keyboard.Key.esc:
                        pt = POINT()
                        windll.user32.GetCursorPos(byref(pt))
                        mouse_x, mouse_y = pt.x, pt.y

                        # Tamanho fixo da captura
                        capture_size = 16
                        start_x = max(mouse_x - capture_size // 2, 0)
                        start_y = max(mouse_y - capture_size // 2, 0)
                        end_x = start_x + capture_size
                        end_y = start_y + capture_size

                        # Validação das coordenadas e captura da imagem
                        try:
                            bbox = (start_x, start_y, end_x, end_y)
                            img = ImageGrab.grab(bbox=bbox)
                            img.save(file_path, format="BMP")
                            print(f"Saved: {file_path}")
                            if self.main_window and hasattr(self.main_window, 'footer'):
                                self.main_window.footer.setText(f"Saved: {file_path}")
                        except Exception as e:
                            print(f"Error: {e}")
                            if self.main_window and hasattr(self.main_window, 'footer'):
                                self.main_window.footer.setText("Error.")

                        return False  # Encerra o listener
                except Exception as e:
                    print(f"Error: {e}")
                    return False  # Encerra o listener

            print("Move the mouse to the desired location and press ESC to capture the image.")
            if self.main_window and hasattr(self.main_window, 'footer'):
                self.main_window.footer.setText(
                    "Move the mouse to the desired location and press ESC to capture the image.")
            QApplication.processEvents()

            # Criação e gerenciamento do listener de forma segura
            with keyboard.Listener(on_press=on_press) as listener:
                listener.join()  # Aguarda até que o listener seja encerrado

        except Exception as e:
            print(f"Image capture error: {e}")

        finally:
            self._image_create_active = False
            print("Finished image capture.")
            if self.main_window and hasattr(self.main_window, 'footer'):
                self.main_window.footer.setText("")

    def cancel_image_create(self):
        """Cancela a captura de imagem."""
        if self._image_create_active:
            self._image_create_cancelled = True
            if self.main_window and hasattr(self.main_window, 'footer'):
                self.main_window.footer.setText("Image capture has been canceled.")
            QApplication.processEvents()
            print("Image capture has been canceled.")

    def get_cords(self):
        """Captura a posição do mouse relativa à janela selecionada ao pressionar ESC."""
        if not self.pid:
            print("No window have been selected.")
            if self.main_window and hasattr(self.main_window, 'footer'):
                self.main_window.footer.setText("Select a window before capturing the coordinates.")
            QApplication.processEvents()
            return

        # Impede execução simultânea
        if getattr(self, "_get_cords_active", False):
            print("The coordinate capture is already underway.")
            if self.main_window and hasattr(self.main_window, 'footer'):
                self.main_window.footer.setText("The coordinate capture is already underway.")
            QApplication.processEvents()
            return

        self._get_cords_active = True
        self._get_cords_cancelled = False

        try:
            # Obtém o identificador da janela (HWND) pelo PID
            hwnd = None

            def enum_callback(handle, _):
                _, process_pid = win32process.GetWindowThreadProcessId(handle)
                if process_pid == self.pid and win32gui.IsWindowVisible(handle):
                    nonlocal hwnd
                    hwnd = handle

            win32gui.EnumWindows(enum_callback, None)

            if not hwnd:
                print("The selected window could not be found.")
                if self.main_window and hasattr(self.main_window, 'footer'):
                    self.main_window.footer.setText("The selected window could not be found.")
                QApplication.processEvents()
                self._get_cords_active = False
                return

            print(f"Janela selecionada (HWND): {hwnd}")

            # Obtém as coordenadas do cliente da janela
            client_pos = win32gui.ClientToScreen(hwnd, (0, 0))
            client_x, client_y = client_pos

            def on_press(key):
                try:
                    if self._get_cords_cancelled:
                        print("Coordinate capture has been canceled.")
                        return False

                    if key == keyboard.Key.esc:
                        pt = POINT()
                        windll.user32.GetCursorPos(ctypes.byref(pt))
                        mouse_x, mouse_y = pt.x, pt.y

                        # Calcula a posição relativa
                        relative_x = mouse_x - client_x
                        relative_y = mouse_y - client_y

                        # Validação dos valores capturados
                        if isinstance(relative_x, int) and isinstance(relative_y, int):
                            # Atualizar a configuração de spot farm
                            self.spot_farm_config['spot_farm'] = f"{relative_x},{relative_y}"
                            print(f"Coordenadas relativas capturadas: {relative_x},{relative_y}")
                        else:
                            print("Erro: Coordenadas capturadas são inválidas.")
                            if self.main_window and hasattr(self.main_window, 'footer'):
                                self.main_window.footer.setText("Error when capturing coordinates.")
                            return False

                        if self.main_window and hasattr(self.main_window, 'footer'):
                            self.main_window.footer.setText("")
                        QApplication.processEvents()
                        return False  # Encerra o listener
                except Exception as e:
                    print(f"Erro no listener de teclado: {e}")
                    if self.main_window and hasattr(self.main_window, 'footer'):
                        self.main_window.footer.setText("Error when capturing coordinates.")
                    QApplication.processEvents()
                    return False  # Garante que o listener será encerrado

            if self.main_window and hasattr(self.main_window, 'footer'):
                self.main_window.footer.setText(
                    "Move the mouse to the desired location and press ESC to capture the coordinates."
                )
            QApplication.processEvents()

            # Criação e gerenciamento do listener de forma segura
            listener = keyboard.Listener(on_press=on_press)
            listener.start()
            listener.wait()  # Aguarda até que o listener seja encerrado

        except Exception as e:
            print(f"Erro ao capturar posição relativa: {e}")
            if self.main_window and hasattr(self.main_window, 'footer'):
                self.main_window.footer.setText("Error when capturing coordinates.")
            QApplication.processEvents()

        finally:
            self._get_cords_active = False
            print("Captura de coordenadas finalizada.")

    def cancel_get_cords(self):
        """Cancela a captura de coordenadas."""
        if getattr(self, "_get_cords_active", False):
            self._get_cords_cancelled = True
            if self.main_window and hasattr(self.main_window, 'footer'):
                self.main_window.footer.setText("Captura de coordenadas cancelada.")
            QApplication.processEvents()
            print("Captura de coordenadas foi cancelada.")

    def cords_test_l(self):
        """Testa clique esquerdo nas coordenadas salvas"""
        try:
            # Abrir e ler o arquivo JSON
            file_name = f"characters/{self.char_name}.json"
            with open(file_name, "r") as file:
                hwnd_data = json.load(file)

            # Verificar se o JSON contém o `CHAR_NAME` esperado
            if hwnd_data.get("CHAR_NAME") == self.char_name:
                hwnd = hwnd_data["HWND"]
                spot = hwnd_data.get("CORDS", "0,0")  # Exemplo: "59,83"

                # Separar as coordenadas
                spot_split = spot.split(",")  # ["59", "83"]
                xPos = int(spot_split[0])  # Converte o primeiro valor para inteiro
                yPos = int(spot_split[1])  # Converte o segundo valor para inteiro

                print(f"Character: {self.char_name}, HWND: {hwnd}, Spot: ({xPos}, {yPos})")

                # Realizar o clique no formato adequado
                time.sleep(0.1)
                left(hwnd, xPos, yPos)
                return hwnd
            else:
                # Caso o `CHAR_NAME` não corresponda
                print(f"No HWND found for character: {self.char_name}")
                return None

        except FileNotFoundError:
            print("Error: JSON file not found.")
        except json.JSONDecodeError:
            print("Error: JSON file is not properly formatted.")
        except KeyError as e:
            print(f"Error: Missing key in JSON: {e}")
        except Exception as e:
            print(f"An unexpected error occurred: {e}")

    def cords_test_r(self):
        """Testa clique direito nas coordenadas salvas"""
        try:
            # Abrir e ler o arquivo JSON
            file_name = f"characters/{self.char_name}.json"
            with open(file_name, "r") as file:
                hwnd_data = json.load(file)

            # Verificar se o JSON contém o `CHAR_NAME` esperado
            if hwnd_data.get("CHAR_NAME") == self.char_name:
                hwnd = hwnd_data["HWND"]
                spot = hwnd_data.get("CORDS", "0,0")  # Exemplo: "59,83"

                # Separar as coordenadas
                spot_split = spot.split(",")  # ["59", "83"]
                xPos = int(spot_split[0])  # Converte o primeiro valor para inteiro
                yPos = int(spot_split[1])  # Converte o segundo valor para inteiro

                print(f"Character: {self.char_name}, HWND: {hwnd}, Spot: ({xPos}, {yPos})")

                # Realizar o clique no formato adequado
                time.sleep(0.1)
                right(hwnd, xPos, yPos)
                return hwnd
            else:
                # Caso o `CHAR_NAME` não corresponda
                print(f"No HWND found for character: {self.char_name}")
                return None

        except FileNotFoundError:
            print("Error: JSON file not found.")
        except json.JSONDecodeError:
            print("Error: JSON file is not properly formatted.")
        except KeyError as e:
            print(f"Error: Missing key in JSON: {e}")
        except Exception as e:
            print(f"An unexpected error occurred: {e}")

    def spot_farm_test(self):
        """Testa o spot farm configurado"""
        try:
            # Abrir e ler o arquivo JSON
            file_name = f"characters/{self.char_name}.json"
            with open(file_name, "r") as file:
                hwnd_data = json.load(file)

            # Verificar se o JSON contém o `CHAR_NAME` esperado
            if hwnd_data.get("CHAR_NAME") == self.char_name:
                hwnd = hwnd_data["HWND"]
                spot = hwnd_data.get("SPOT_FARM", "0,0")  # Exemplo: "59,83"

                # Separar as coordenadas
                spot_split = spot.split(",")  # ["59", "83"]
                xPos = int(spot_split[0])  # Converte o primeiro valor para inteiro
                yPos = int(spot_split[1])  # Converte o segundo valor para inteiro

                print(f"Character: {self.char_name}, HWND: {hwnd}, Spot: ({xPos}, {yPos})")

                # Realizar o clique no formato adequado
                time.sleep(0.1)
                right(hwnd, xPos - 20, yPos - 20)
                time.sleep(0.2)
                right(hwnd, xPos + 20, yPos + 20)
                time.sleep(0.2)
                right(hwnd, xPos, yPos)
                time.sleep(0.1)
                return hwnd
            else:
                # Caso o `CHAR_NAME` não corresponda
                print(f"No HWND found for character: {self.char_name}")
                return None

        except FileNotFoundError:
            print("Error: JSON file not found.")
        except json.JSONDecodeError:
            print("Error: JSON file is not properly formatted.")
        except KeyError as e:
            print(f"Error: Missing key in JSON: {e}")
        except Exception as e:
            msg = QMessageBox()
            msg.setWindowTitle("Error")
            msg.setIcon(QMessageBox.Icon.Warning)
            msg.setText("Set (Spot Farm) coordinates and press (Save) before test.")
            msg.setDefaultButton(QMessageBox.StandardButton.Ok)
            msg.setStyleSheet("QLabel { font-size: 14px; }")
            msg.exec()
            print(f"An unexpected error occurred: {e}")

    def save_settings(self):
        """Salva as configurações do personagem"""
        if self.unlock and self.char_name != "Selecione um Personagem":
            try:
                with open('characters/hwnd.json', 'r') as file:
                    hwnd_data = json.load(file)

                # Loop through the JSON data to find the matching character_name
                hwnd = None
                pid = None
                for item in hwnd_data:
                    if item["character_name"] == self.char_name:
                        hwnd = item["hwnd"]
                        pid = item["pid"]
                        break

                if not hwnd or not pid:
                    print(f"Could not find HWND/PID for character: {self.char_name}")
                    return

                settings = {
                    "CHAR_NAME": self.char_name,
                    "CHAR_TYPE": self.char_class.currentText(),
                    "HWND": hwnd,
                    "PID": pid,
                    "RESOLUTION": self.resolution.currentText(),
                    "LOW_HP": self.low_hp_slider.value(),
                    "LOW_MP": self.low_mp_slider.value(),
                    "BATTLE_LOW_HP": self.low_hp_battle_slider.value(),
                    "BATTLE_LOW_MP": self.low_mp_battle_slider.value(),
                    "LURE_TIME": self.lure_time_slider.value(),
                    "PET_FOOD_DELAY": self.pet_food_delay_slider.value(),
                    "BUFF_DELAY": self.buff_delay_slider.value(),
                    "DELETER_BOT": "ON" if self.deleter_checkbox.isChecked() else "OFF",
                    "DELETER_DELAY": getattr(self, 'deleter_delay', 30),  # Usar valor do diálogo
                    "SPOT_FARM": self.spot_farm_config.get('spot_farm', ''),  # Usar dados do diálogo
                    "GET_BACK": "ON" if self.get_back_checkbox.isChecked() else "OFF",
                    "FOLLOW_LEADER": "ON" if self.follow_leader_checkbox.isChecked() else "OFF",
                    "DISTANCE": self.max_distance,
                    "REVIVE_AND_BACK": "ON" if self.revive_back_checkbox.isChecked() else "OFF",
                    "AUTO_PICK": "ON" if self.pickup_items_checkbox.isChecked() else "OFF",
                    "DEBUG_AP": "ON" if self.debug_ap_checkbox.isChecked() else "OFF",
                    "SELL_ITEMS": "ON" if self.sell_items_checkbox.isChecked() else "OFF",
                    "SIN_SPAM": "ON" if self.sin_spam_checkbox.isChecked() else "OFF",
                    "KILL_SANTA": "ON" if self.kill_santa_checkbox.isChecked() else "OFF",
                }

                # Adicionar configurações do sell usando apenas o diálogo
                settings.update({
                    "NPC_NAME": self.sell_items_config.get('npc_name', ''),
                    "NPC_COORDS": self.sell_items_config.get('npc_coords', ''),
                    "USE_TELEPORT": "ON" if self.sell_items_config.get('return_charm_enabled', False) else "OFF",
                    "TELEPORT": self.sell_items_config.get('return_charm_shortcut', ''),
                    "USE_MOUNT": "ON" if self.sell_items_config.get('mount_enabled', False) else "OFF",
                    "MAX_ITEMS": self.sell_items_config.get('max_items', 30),
                    "INITIAL_SLOT": self.sell_items_config.get('initial_slot', '0,0'),
                    "SELL_ITEM_COORDS": self.sell_items_config.get('sell_item_coords', '0,0'),
                    "SELL_NPC_COORDS": self.sell_items_config.get('npc_talk', '0,0'),
                    "CITY_COORDS": self.sell_items_config.get('city_coords', '0,0'),
                    "SURROUNDS_COORDS": self.sell_items_config.get('surrounds', '0,0'),
                    "SURR_INPUT_COORDS": self.sell_items_config.get('surr_input', '0,0'),
                    "SURR_CLOSE_COORDS": self.sell_items_config.get('surr_close', '0,0'),
                    "FIRST_LINK_COORDS": self.sell_items_config.get('first_link', '0,0'),
                    "SELL_BUTTON_COORDS": self.sell_items_config.get('sell_button', '0,0'),
                })

                # Adicionar configurações relacionadas ao BC (Back Card) com valores padrão
                settings.update({
                    "TELEPORT_GUILD": "",
                    "TELEPORT_STONE": "",
                    "BUY_CHARM": "OFF",
                    "USE_GUILD": "OFF",
                    "MEMBER_RESETER": "OFF",
                    "MEMBER_FARMER": "OFF",
                    "RETURN_EVERY": "30",
                    "STANDART_ROUTE": "OFF",
                    "SAFE_ROUTE": "OFF",
                    "BC_STAMINA": "OFF",
                    "BC_MANA": "OFF",
                    "BC_FAIRY": "OFF",
                    "USE_AOE": "OFF",
                    "USE_AOE_UNTIL": 50,
                    "STAMINA_COMBO": "OFF",
                    "COMBO": 3,
                    "BC_ATK_1": "F1",
                    "BC_ATK_2": "F2",
                    "BC_ATK_3": "F3",
                    "BC_ATK_AOE": "F4",
                    "BREAK_SOUL": "F5",
                    "BC_ATK_COMBO": "F6",
                    "ATK_DELAY": 500,
                    "BC_MOUNT": "F7",
                    "BC_MOUNT_SPEED": "F8",
                    "BC_PET_FOOD": "F9",
                    "BC_POT_HP": "F10",
                    "BC_POT_MP": "F11",
                    "BC_POT_HP_BATTLE": "F10",
                    "BC_POT_MP_BATTLE": "F11",
                    "BC_SIT": "F12",
                    "BC_WIZZ_SUPER": "1",
                    "BC_HEALING_SPELL": "2",
                    "BC_LOW_HP": 50,
                    "BC_LOW_MP": 50,
                    "BC_BATTLE_LOW_HP": 70,
                    "BC_BATTLE_LOW_MP": 70,
                    "PICK_BOX": "OFF",
                    "MANUAL_PICK": "OFF",
                })

                # Adicionar configurações do BC se disponível
                if self.bc:
                    try:
                        settings.update({
                            "BC_LOW_HP": getattr(self.bc, 'bc_low_hp_slider', None).value() if hasattr(self.bc, 'bc_low_hp_slider') else 40,
                            "BC_LOW_MP": getattr(self.bc, 'bc_low_mp_slider', None).value() if hasattr(self.bc, 'bc_low_mp_slider') else 20,
                        })
                    except:
                        pass

                file_name = f"characters/{self.char_name}.json"
                os.makedirs("characters", exist_ok=True)

                with open(file_name, "w") as json_file:
                    json.dump(settings, json_file, indent=4)
                print("Settings saved.")
            except Exception as e:
                print(f"Error saving settings: {e}")
        else:
            print("No character selected or not unlocked")

    def load_settings(self):
        """Carrega as configurações do personagem"""
        try:
            file_name = f"characters/{self.char_name}.json"

            with open(file_name, "r") as json_file:
                settings = json.load(json_file)
                
                # Carregar configurações básicas
                self.char_class.setCurrentText(settings.get("CHAR_TYPE", "Stamina"))
                self.resolution.setCurrentText(settings.get("RESOLUTION", "800*600"))
                self.low_hp_slider.setValue(int(settings.get("LOW_HP", 40)))
                self.low_mp_slider.setValue(int(settings.get("LOW_MP", 20)))
                self.low_hp_battle_slider.setValue(int(settings.get("BATTLE_LOW_HP", 30)))
                self.low_mp_battle_slider.setValue(int(settings.get("BATTLE_LOW_MP", 25)))
                self.lure_time_slider.setValue(int(settings.get("LURE_TIME", 3)))
                self.pet_food_delay_slider.setValue(settings.get("PET_FOOD_DELAY", 120))
                self.buff_delay_slider.setValue(settings.get("BUFF_DELAY", 300))
                self.deleter_checkbox.setChecked(settings.get("DELETER_BOT", "ON") == "ON")
                
                # Carregar deleter delay na propriedade (para o diálogo)
                self.deleter_delay = settings.get("DELETER_DELAY", 30)
                
                # Carregar spot farm nos campos virtuais e configuração
                spot_farm_coords = settings.get("SPOT_FARM", "")
                self.spot_farm_config['spot_farm'] = spot_farm_coords
                
                self.get_back_checkbox.setChecked(settings.get("GET_BACK", "ON") == "ON")
                self.follow_leader_checkbox.setChecked(settings.get("FOLLOW_LEADER", "OFF") == "ON")
                self.max_distance = settings.get("DISTANCE", 25)
                self.revive_back_checkbox.setChecked(settings.get("REVIVE_AND_BACK", "ON") == "ON")
                self.pickup_items_checkbox.setChecked(settings.get("AUTO_PICK", "ON") == "ON")
                self.debug_ap_checkbox.setChecked(settings.get("DEBUG_AP", "OFF") == "ON")
                self.sell_items_checkbox.setChecked(settings.get("SELL_ITEMS", "ON") == "ON")
                self.sin_spam_checkbox.setChecked(settings.get("SIN_SPAM", "OFF") == "ON")
                self.kill_santa_checkbox.setChecked(settings.get("KILL_SANTA", "OFF") == "ON")

                print("Settings loaded.")
        except Exception as e:
            print(f"Error loading settings for {self.char_name}: {e}")
            print(f"Saving new settings for {self.char_name}.")
            self.save_settings()

    def update_pid(self, pid):
        """Atualiza o PID e o nome do personagem dinamicamente."""
        self.unlock = True
        self.pid = pid
        
        try:
            self.pointers = Pointers(self.pid)
            print(f"Pointers initialized for PID: {pid}")
        except Exception as e:
            print(f"Error initializing Pointers: {e}")
            return

        # Obter o nome do personagem usando pointers
        try:
            self.char_name = self.pointers.get_char_name()
            print(f"Character name obtained: {self.char_name}")
            
            if self.char_name and self.char_name != "Offline Account":
                self.title_label.setText(f"{self.char_name}")
                
                # Atualizar informações do personagem
                try:
                    level = self.pointers.get_level()
                    current_xp = self.pointers.get_current_xp()
                    max_xp = self.pointers.get_max_xp()
                    
                    self.level_label.setText(f"Nível: {level}")
                    
                    # Formatação do XP
                    if max_xp > 0:
                        xp_formatted = f"{current_xp:,.0f}".replace(',', '.')
                        xp_perc = int((current_xp / max_xp) * 100)
                        self.xp_label.setText(f"XP: {xp_formatted} ({xp_perc}%)")
                    else:
                        self.xp_label.setText("XP: -- (---%)")
                        
                except Exception as e:
                    print(f"Error getting character stats: {e}")
                    self.level_label.setText("Nível: --")
                    self.xp_label.setText("XP: -- (---%)")
            else:
                self.char_name = f"Character_{pid}"
                self.title_label.setText(self.char_name)
                self.level_label.setText("Nível: --")
                self.xp_label.setText("XP: -- (---%)")
                
        except Exception as e:
            print(f"Error getting character name: {e}")
            self.char_name = f"Character_{pid}"
            self.title_label.setText(self.char_name)
            self.level_label.setText("Nível: --")
            self.xp_label.setText("XP: -- (---%)")
        
        # Carregar configurações para este personagem
        self.load_settings()
