from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QScrollArea, QFrame
from PyQt6.QtWidgets import QHBoxLayout, QVBoxLayout, QLabel, QPushButton, QProgressBar, QSizePolicy
from PyQt6.QtCore import Qt
from utils import load_stylesheet

class PlayerInfoWidget(QWidget):
    def __init__(self, player_data, parent=None):
        super().__init__(parent)
        self.player_data = player_data

        self.setObjectName("PlayerInfoWidget")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(8, 6, 8, 6)
        main_layout.setSpacing(12)

        # Info principal (nome, level)
        info_layout = QVBoxLayout()
        info_layout.setSpacing(2)
        name_label = QLabel(f"<b>{self.player_data.name}</b>")
        name_label.setObjectName("PlayerNameLabel")
        
        # Layout horizontal para level e XP
        level_xp_layout = QHBoxLayout()
        level_xp_layout.setContentsMargins(0, 0, 0, 0)
        level_xp_layout.setSpacing(0)
        
        level_label = QLabel(f"Nível: {self.player_data.level}")
        level_label.setObjectName("PlayerLevelLabel")
        level_xp_layout.addWidget(level_label)
        
        # Spacer para space-between
        level_xp_layout.addStretch()
        
        # XP atual com formatação
        xp_formatted = f"{self.player_data.current_xp:,.0f}".replace(',', '.')
        xp_perc = int((self.player_data.current_xp / self.player_data.max_xp) * 100) if self.player_data.max_xp else 0
        xp_label = QLabel(f"{xp_formatted} ({xp_perc}%)")
        
        xp_label.setObjectName("PlayerXPLabel")
        level_xp_layout.addWidget(xp_label)
        
        info_layout.addWidget(name_label)
        info_layout.addLayout(level_xp_layout)

        # Barras de HP e MP
        hp_bar = QProgressBar()
        hp_bar.setMaximum(self.player_data.max_health)
        hp_bar.setValue(self.player_data.health)
        hp_perc = int((self.player_data.health / self.player_data.max_health) * 100) if self.player_data.max_health else 0
        hp_bar.setFormat(f"HP: {self.player_data.health}/{self.player_data.max_health} ({hp_perc}%)")
        hp_bar.setObjectName("PlayerHPBar")
        hp_bar.setTextVisible(True)
        hp_bar.setFixedHeight(18)
        info_layout.addWidget(hp_bar)

        mp_bar = QProgressBar()
        mp_bar.setMaximum(self.player_data.max_mana)
        mp_bar.setValue(self.player_data.mana)
        mp_perc = int((self.player_data.mana / self.player_data.max_mana) * 100) if self.player_data.max_mana else 0
        mp_bar.setFormat(f"MP: {self.player_data.mana}/{self.player_data.max_mana} ({mp_perc}%)")
        mp_bar.setObjectName("PlayerMPBar")
        mp_bar.setTextVisible(True)
        mp_bar.setFixedHeight(18)
        info_layout.addWidget(mp_bar)

        main_layout.addLayout(info_layout)

        # Botões à direita
        btn_layout = QVBoxLayout()
        btn_layout.setSpacing(4)
        btn_layout.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)

        self.start_btn = QPushButton("Iniciar")
        self.start_btn.setObjectName("PlayerStartButton")
        self.stop_btn = QPushButton("Parar")
        self.stop_btn.setObjectName("PlayerStopButton")
        self.details_btn = QPushButton("Ver Detalhes")
        self.details_btn.setObjectName("PlayerDetailsButton")

        for btn in (self.start_btn, self.stop_btn, self.details_btn):
            btn.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
            btn.setMinimumWidth(80)
            btn_layout.addWidget(btn)

        main_layout.addLayout(btn_layout)

class GroupContainerWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)

        self.setStyleSheet(load_stylesheet("group_container_widget.qss"))

        self._main_layout = QVBoxLayout(self)
        self._main_layout.setContentsMargins(8, 8, 8, 8)
        self._main_layout.setSpacing(6)

        # Header com título e botões de controle global
        header_layout = QHBoxLayout()
        header_layout.setContentsMargins(0, 0, 0, 0)
        header_layout.setSpacing(8)

        self._title = QLabel("Grupo - Nome do Grupo")
        self._title.setObjectName("GroupContainerWidgetTitle")
        header_layout.addWidget(self._title)

        # Espaçador para empurrar os botões para a direita
        header_layout.addStretch()

        # Botões de controle global
        self.start_all_btn = QPushButton("Iniciar Todos")
        self.start_all_btn.setObjectName("StartAllButton")
        self.start_all_btn.setMinimumWidth(100)
        
        self.stop_all_btn = QPushButton("Parar Todos")
        self.stop_all_btn.setObjectName("StopAllButton")  
        self.stop_all_btn.setMinimumWidth(100)

        header_layout.addWidget(self.start_all_btn)
        header_layout.addWidget(self.stop_all_btn)

        self._main_layout.addLayout(header_layout)

        # Scroll area para os jogadores
        self._scroll_area = QScrollArea(self)
        self._scroll_area.setWidgetResizable(True)
        self._scroll_area.setObjectName("GroupContainerWidgetScrollArea")
        
        self._players_container = QWidget()
        self._players_container.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        
        self._players_layout = QVBoxLayout(self._players_container)
        self._players_layout.setContentsMargins(0, 0, 0, 0)
        self._players_layout.setSpacing(6)
        # IMPORTANTE: Alinhamento para o topo
        self._players_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        
        self._scroll_area.setWidget(self._players_container)
        self._main_layout.addWidget(self._scroll_area)

        # Mensagem para quando não há jogadores
        self._empty_message = QLabel("Nenhum jogador no grupo")
        self._empty_message.setObjectName("EmptyGroupMessage")
        self._empty_message.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._empty_message.hide()  # Inicialmente oculto
        
        self.player_widgets = []

        # Conectar botões globais
        self.connect_global_buttons()

    def set_title(self, title):
        self._title.setText(f"Grupo - {title}")

    def set_players(self, player_list):
        # Limpa todo o layout primeiro
        while self._players_layout.count():
            child = self._players_layout.takeAt(0)
            if child.widget():
                child.widget().setParent(None)
            elif child.spacerItem():
                # Remove stretch items
                pass
        
        # Limpa lista de widgets
        self.player_widgets.clear()

        # Verifica se há jogadores
        if not player_list:
            # Mostra mensagem de grupo vazio
            self._players_layout.addWidget(self._empty_message)
            self._empty_message.show()
        else:
            # Oculta mensagem vazia
            self._empty_message.hide()
            
            # Adiciona jogadores
            for player in player_list:
                pw = PlayerInfoWidget(player)
                self._players_layout.addWidget(pw)
                self.player_widgets.append(pw)
            
            # Conecta botões dos jogadores para atualizar estado global
            self._connect_player_buttons_to_global_update()
            
            # Adiciona stretch APENAS uma vez no final
            self._players_layout.addStretch(1)
        
        # Atualiza estado dos botões globais
        self._update_global_buttons_state()

    def add_player(self, player_data):
        """Adiciona um jogador individual"""
        # Se estava mostrando mensagem vazia, remove ela
        if self._empty_message.parent() == self._players_container:
            self._players_layout.removeWidget(self._empty_message)
            self._empty_message.hide()
        
        # Remove qualquer stretch existente
        self._remove_stretch()
        
        # Adiciona novo jogador
        pw = PlayerInfoWidget(player_data)
        self._players_layout.addWidget(pw)
        self.player_widgets.append(pw)
        
        # Conecta botões do novo jogador
        self._connect_single_player_buttons(pw)
        
        # Adiciona stretch no final
        self._players_layout.addStretch(1)
        
        # Atualiza estado dos botões globais
        self._update_global_buttons_state()

    def remove_player(self, player_name):
        """Remove um jogador específico"""
        for widget in self.player_widgets[:]:  # Cópia da lista
            if widget.player_data.name == player_name:
                self._players_layout.removeWidget(widget)
                widget.setParent(None)
                self.player_widgets.remove(widget)
                break
        
        # Se não há mais jogadores, mostra mensagem vazia
        if not self.player_widgets:
            self._remove_stretch()
            self._players_layout.addWidget(self._empty_message)
            self._empty_message.show()
        
        # Atualiza estado dos botões globais
        self._update_global_buttons_state()
        
    def _connect_player_buttons_to_global_update(self):
        """Conecta todos os botões dos jogadores para atualizar estado global"""
        for widget in self.player_widgets:
            self._connect_single_player_buttons(widget)
    
    def _connect_single_player_buttons(self, player_widget):
        """Conecta botões de um jogador específico para atualizar estado global"""
        player_widget.start_btn.clicked.connect(self._update_global_buttons_state)
        player_widget.stop_btn.clicked.connect(self._update_global_buttons_state)
        
    def _remove_stretch(self):
        """Remove todos os stretch items do layout"""
        for i in reversed(range(self._players_layout.count())):
            item = self._players_layout.itemAt(i)
            if item and item.spacerItem():
                self._players_layout.removeItem(item)

    def clear_players(self):
        """Remove todos os jogadores"""
        self.set_players([])

    def start_all_players(self):
        """Aciona o botão 'Iniciar' de todos os jogadores"""
        for widget in self.player_widgets:
            if widget.start_btn.isEnabled():
                widget.start_btn.click()
        
        # Atualiza estado dos botões globais
        self._update_global_buttons_state()

    def stop_all_players(self):
        """Aciona o botão 'Parar' de todos os jogadores"""
        for widget in self.player_widgets:
            if widget.stop_btn.isEnabled():
                widget.stop_btn.click()
        
        # Atualiza estado dos botões globais
        self._update_global_buttons_state()

    def _update_global_buttons_state(self):
        """Atualiza o estado dos botões globais baseado nos jogadores"""
        if not self.player_widgets:
            # Sem jogadores - desabilita ambos
            self.start_all_btn.setEnabled(False)
            self.stop_all_btn.setEnabled(False)
            return
        
        # Verifica se algum jogador pode ser iniciado/parado
        can_start = any(widget.start_btn.isEnabled() for widget in self.player_widgets)
        can_stop = any(widget.stop_btn.isEnabled() for widget in self.player_widgets)
        
        self.start_all_btn.setEnabled(can_start)
        self.stop_all_btn.setEnabled(can_stop)

    def connect_global_buttons(self):
        """Conecta os botões globais às suas respectivas funções"""
        self.start_all_btn.clicked.connect(self.start_all_players)
        self.stop_all_btn.clicked.connect(self.stop_all_players)
        
        # Conecta também aos botões individuais para atualizar estado global
        self._connect_player_buttons_to_global_update()