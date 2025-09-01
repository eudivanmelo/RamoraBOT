from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QPushButton, QProgressBar, QComboBox,
                             QSlider, QCheckBox, QLineEdit, QFrame, QSizePolicy,
                             QSpacerItem)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QIcon
from utils import load_stylesheet, load_svg_icon_path
from gui.dialogs import DistanceConfigDialog, DeleterConfigDialog, SellItemsConfigDialog, SpotFarmConfigDialog

class CharacterContainerWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        
        self.player_data = None
        self.pid = None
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
        
        # Seguir Líder (sem botão de configuração)
        self.follow_leader_checkbox = QCheckBox("Seguir Líder")
        self.follow_leader_checkbox.setObjectName("CharacterCheckBox")
        
        checkboxes_layout.addLayout(create_checkbox_line(self.follow_leader_checkbox))
        
        # Sin Spam (sem botão de configuração)
        self.sin_spam_checkbox = QCheckBox("Sin Spam")
        self.sin_spam_checkbox.setObjectName("CharacterCheckBox")
        
        checkboxes_layout.addLayout(create_checkbox_line(self.sin_spam_checkbox))
        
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
        
        # Deleter Delay
        deleter_delay_layout = QHBoxLayout()
        self.deleter_delay_label = QLabel("Deleter Delay: 30 sec")
        self.deleter_delay_label.setObjectName("CharacterValueLabel")
        deleter_delay_layout.addWidget(self.deleter_delay_label)
        deleter_delay_layout.addItem(QSpacerItem(20, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum))
        
        self.deleter_delay_slider = QSlider(Qt.Orientation.Horizontal)
        self.deleter_delay_slider.setObjectName("CharacterSlider")
        self.deleter_delay_slider.setRange(10, 300)
        self.deleter_delay_slider.setValue(30)
        self.deleter_delay_slider.valueChanged.connect(self._update_deleter_delay_label)
        deleter_delay_layout.addWidget(self.deleter_delay_slider)
        main_column_layout.addLayout(deleter_delay_layout)
        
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
        """Define os dados do jogador para exibição"""
        self.player_data = player_data
        if player_data:
            self.title_label.setText(player_data.name)
            self.level_label.setText(f"Nível: {player_data.level}")
            
            # Formatação do XP
            xp_formatted = f"{player_data.current_xp:,.0f}".replace(',', '.')
            xp_perc = int((player_data.current_xp / player_data.max_xp) * 100) if player_data.max_xp else 0
            self.xp_label.setText(f"XP: {xp_formatted} ({xp_perc}%)")
            
            # Verificar tipo de personagem para MP
            self._update_mp_bar_visibility()
            self._update_bars()
        else:
            self.title_label.setText("Selecione um Personagem")
            self.level_label.setText("Nível: --")
            self.xp_label.setText("XP: -- (---%)")
            self.hp_bar.setValue(0)
            self.mp_bar.setValue(0)
    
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
        if self.player_data:
            # Calcular porcentagens
            hp_percent = int((self.player_data.health / self.player_data.max_health) * 100) if self.player_data.max_health > 0 else 0
            mp_percent = int((self.player_data.mana / self.player_data.max_mana) * 100) if self.player_data.max_mana > 0 else 0
            
            # Atualizar barra de HP
            self.hp_bar.setValue(hp_percent)
            self.hp_bar.setFormat(f"HP: {self.player_data.health}/{self.player_data.max_health} ({hp_percent}%)")
            
            # Atualizar barra de MP apenas se não for Stamina
            if self.mp_bar.isEnabled():
                self.mp_bar.setValue(mp_percent)
                self.mp_bar.setFormat(f"MP: {self.player_data.mana}/{self.player_data.max_mana} ({mp_percent}%)")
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
    
    def _update_deleter_delay_label(self):
        self.deleter_delay_label.setText(f"Deleter Delay: {self.deleter_delay_slider.value()} sec")
    
    def _open_distance_config(self):
        """Abre o diálogo de configuração de distância máxima"""
        distance, ok = DistanceConfigDialog.get_distance_config(self, self.max_distance)
        if ok:
            self.max_distance = distance
    
    def _open_deleter_config(self):
        """Abre o diálogo de configuração do deleter"""
        delay, ok = DeleterConfigDialog.get_deleter_config(
            self, 
            getattr(self, 'deleter_delay', 30)
        )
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
