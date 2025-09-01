from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, 
    QInputDialog, QMessageBox, QTreeView, QMenu, QApplication
)
from PyQt6.QtGui import QStandardItemModel, QStandardItem, QAction, QFont, QIcon
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtSvg import QSvgRenderer
from PyQt6.QtGui import QPixmap, QPainter

from utils import load_stylesheet, load_svg_icon_path
from core.models import PlayerData

class CharacterListWidget(QWidget):
    itemSelected = pyqtSignal(object, str)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        self.data = {
            "Sem Grupo": []
        }
        
        self.setFixedWidth(200)
        self.setStyleSheet(load_stylesheet("character_list.qss"))
        self._create_widgets()
        self._setup_layout()
        self.load_data()

    def _create_widgets(self):
        """Cria e configura os widgets do componente."""
        self.title_label = QLabel("PERSONAGENS")
        
        self.model = QStandardItemModel()
        self.tree_view = QTreeView()
        self.tree_view.setHeaderHidden(True)
        self.tree_view.setModel(self.model)
        self.tree_view.setIndentation(15)
        self.tree_view.setExpandsOnDoubleClick(True)
        
        # Configurar menu de contexto
        self.tree_view.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.tree_view.customContextMenuRequested.connect(self.show_context_menu)
        
        # Conectar sinais
        self.tree_view.clicked.connect(self.on_item_clicked)
        self.tree_view.doubleClicked.connect(self.on_item_double_clicked)

        # Botões de controle
        self.refresh_button = QPushButton()
        self.refresh_button.setIcon(QIcon(load_svg_icon_path("refresh.svg")))
        self.add_button = QPushButton()
        self.add_button.setIcon(QIcon(load_svg_icon_path("add.svg")))
        self.remove_button = QPushButton()
        self.remove_button.setIcon(QIcon(load_svg_icon_path("trash.svg")))

        # Conectar botões
        self.refresh_button.clicked.connect(self.refresh_list)
        self.add_button.clicked.connect(self.add_new_character)
        self.remove_button.clicked.connect(self.remove_selected_item)
        
    def _setup_layout(self):
        """Configura o layout do componente."""
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)

        # Layout superior com título e botões
        top_layout = QHBoxLayout()
        top_layout.setSpacing(1)
        top_layout.setContentsMargins(0, 0, 0, 0)
        top_layout.addWidget(self.title_label)
        top_layout.addStretch()
        top_layout.addWidget(self.refresh_button)
        top_layout.addWidget(self.add_button)
        top_layout.addWidget(self.remove_button)

        main_layout.addLayout(top_layout)
        main_layout.addWidget(self.tree_view)

    def _get_character_icon(self, status="offline"):
        """Retorna o ícone SVG para o status online/offline."""
        size = 12  # Tamanho desejado
        svg_path = load_svg_icon_path(f"{status}.svg")
        renderer = QSvgRenderer(svg_path)
        pixmap = QPixmap(size, size)
        pixmap.fill(Qt.GlobalColor.transparent)
        painter = QPainter(pixmap)
        renderer.render(painter)
        painter.end()
        return QIcon(pixmap)

    def load_data(self):
        """Carrega os dados no QTreeView."""
        self.model.clear()
        # Adiciona os personagens 'sem grupo' diretamente na raiz
        for player in self.data.get("Sem Grupo", []):
            char_item = QStandardItem(player.name)
            char_item.setIcon(self._get_character_icon("online" if player.connected else "offline"))
            char_item.setData({"type": "character", "player": player, "group": None}, Qt.ItemDataRole.UserRole)
            self.model.appendRow(char_item)

        # Adiciona os grupos com seus personagens
        for group_name, players in self.data.items():
            if group_name == "Sem Grupo":
                continue

            group_item = QStandardItem(group_name)
            group_item.setData({"type": "group", "name": group_name, "players": players}, Qt.ItemDataRole.UserRole)
            group_item.setFlags(group_item.flags() | Qt.ItemFlag.ItemIsDropEnabled)
            font = QFont("Segoe UI", 13, QFont.Weight.Bold)
            group_item.setFont(font)
            self.model.appendRow(group_item)

            for player in players:
                char_item = QStandardItem(player.name)
                char_item.setIcon(self._get_character_icon("online" if player.connected else "offline"))
                char_item.setData({"type": "character", "player": player, "group": group_name}, Qt.ItemDataRole.UserRole)
                group_item.appendRow(char_item)

        self.tree_view.expandAll()

    def add_character(self, character_name, group_name=None):
        """Adiciona um personagem, opcionalmente a um grupo."""
        if not character_name.strip():
            return
        character_name = character_name.strip()
        player = PlayerData(pid=None)
        player.name = character_name
        # Aqui você pode preencher outros campos do PlayerData se necessário
        if group_name and group_name != "Sem Grupo":
            if group_name not in self.data:
                self.create_group(group_name)
            self.data[group_name].append(player)
        else:
            self.data["Sem Grupo"].append(player)
        self.load_data()
    
    def create_group(self, group_name):
        """Cria um novo grupo."""
        if not group_name.strip():
            return
            
        group_name = group_name.strip()
        
        if group_name in self.data:
            QMessageBox.warning(self, "Erro", f"O grupo '{group_name}' já existe!")
            return
            
        self.data[group_name] = []
        self.load_data()
        return True
    
    def move_character_to_group(self, character_name, from_group, to_group):
        """Move um personagem entre grupos."""
        if from_group in self.data and character_name in self.data[from_group]:
            # Remove do grupo atual
            self.data[from_group].remove(character_name)
            
            # Adiciona ao novo grupo
            if to_group == "Sem Grupo" or to_group is None:
                self.data["Sem Grupo"].append(character_name)
            else:
                if to_group not in self.data:
                    self.create_group(to_group)
                self.data[to_group].append(character_name)
            
            self.load_data()
    
    def remove_item(self, item_data):
        """Remove um item (personagem ou grupo)."""
        if item_data["type"] == "character":
            # Remover personagem
            character_name = item_data["name"]
            group_name = item_data.get("group", "Sem Grupo")
            
            if group_name is None:
                group_name = "Sem Grupo"
            
            if group_name in self.data and character_name in self.data[group_name]:
                self.data[group_name].remove(character_name)
                self.load_data()
                
        elif item_data["type"] == "group":
            # Remover grupo
            group_name = item_data["name"]
            
            if group_name in self.data:
                characters = self.data[group_name]
                
                if characters:
                    reply = QMessageBox.question(
                        self, 
                        "Remover Grupo", 
                        f"O grupo '{group_name}' contém {len(characters)} personagem(s).\n"
                        "Deseja mover os personagens para 'Sem Grupo' ou removê-los também?",
                        QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No | QMessageBox.StandardButton.Cancel,
                        QMessageBox.StandardButton.Yes
                    )
                    
                    if reply == QMessageBox.StandardButton.Cancel:
                        return
                    elif reply == QMessageBox.StandardButton.Yes:
                        # Mover personagens para "Sem Grupo"
                        self.data["Sem Grupo"].extend(characters)
                
                # Remove o grupo
                del self.data[group_name]
                self.load_data()

    def rename_item(self, item_data):
        """Renomeia um item."""
        old_name = item_data["name"]
        item_type = item_data["type"]
        
        new_name, ok = QInputDialog.getText(
            self, 
            f"Renomear {item_type.title()}", 
            f"Novo nome para '{old_name}':",
            text=old_name
        )
        
        if ok and new_name.strip() and new_name.strip() != old_name:
            new_name = new_name.strip()
            
            if item_type == "group":
                # Renomear grupo
                if new_name in self.data:
                    QMessageBox.warning(self, "Erro", f"O grupo '{new_name}' já existe!")
                    return
                    
                characters = self.data[old_name]
                del self.data[old_name]
                self.data[new_name] = characters
                
            else:  # character
                # Renomear personagem
                group_name = item_data.get("group", "Sem Grupo")
                if group_name is None:
                    group_name = "Sem Grupo"
                
                # Verificar se novo nome já existe
                for group, chars in self.data.items():
                    if new_name in chars:
                        QMessageBox.warning(self, "Erro", f"O personagem '{new_name}' já existe!")
                        return
                
                # Renomear
                if group_name in self.data and old_name in self.data[group_name]:
                    index = self.data[group_name].index(old_name)
                    self.data[group_name][index] = new_name
            
            self.load_data()

    def on_item_clicked(self, index):
        """Callback para clique em item."""
        if index.isValid():
            item = self.model.itemFromIndex(index)
            if item:
                data = item.data(Qt.ItemDataRole.UserRole)
                if data:
                    if data["type"] == "character":
                        # Emitir o nome do personagem ao invés do objeto completo
                        player_name = data["player"].name if hasattr(data["player"], 'name') else str(data["player"])
                        self.itemSelected.emit(player_name, "character")
                    elif data["type"] == "group":
                        # Emitir (nome_do_grupo, lista_de_players)
                        self.itemSelected.emit((data["name"], data["players"]), "group")

    def on_item_double_clicked(self, index):
        """Callback para duplo clique em item."""
        if index.isValid():
            item = self.model.itemFromIndex(index)
            if item:
                data = item.data(Qt.ItemDataRole.UserRole)
                if data and data["type"] == "group":
                    # Expandir/colapsar grupo
                    if self.tree_view.isExpanded(index):
                        self.tree_view.collapse(index)
                    else:
                        self.tree_view.expand(index)

    def copy_selected_item(self):
        """Copia o nome do item selecionado."""
        current_index = self.tree_view.currentIndex()
        if current_index.isValid():
            item = self.model.itemFromIndex(current_index)
            if item:
                data = item.data(Qt.ItemDataRole.UserRole)
                if data:
                    clipboard = QApplication.clipboard()
                    clipboard.setText(data["name"])

    def show_context_menu(self, pos):
        """Mostra o menu de contexto."""
        index = self.tree_view.indexAt(pos)
        context_menu = QMenu(self)
        
        if index.isValid():
            item = self.model.itemFromIndex(index)
            if item:
                data = item.data(Qt.ItemDataRole.UserRole)
                if data:
                    # Opções comuns
                    copy_action = QAction("Copiar Nome", self)
                    copy_action.triggered.connect(self.copy_selected_item)
                    context_menu.addAction(copy_action)
                    
                    rename_action = QAction("Renomear", self)
                    rename_action.triggered.connect(lambda: self.rename_item(data))
                    context_menu.addAction(rename_action)
                    
                    context_menu.addSeparator()
                    
                    if data["type"] == "character":
                        # Menu para personagens
                        move_menu = context_menu.addMenu("Mover para Grupo")
                        
                        # Opção para mover para "Sem Grupo"
                        root_action = QAction("Sem Grupo", self)
                        current_group = data.get("group", "Sem Grupo")
                        root_action.triggered.connect(lambda: self.move_character_to_group(data["name"], current_group, "Sem Grupo"))
                        move_menu.addAction(root_action)
                        
                        # Opções para cada grupo existente
                        groups = [g for g in self.data.keys() if g != "Sem Grupo"]
                        if groups:
                            move_menu.addSeparator()
                            for group_name in groups:
                                if group_name != current_group:
                                    action = QAction(group_name, self)
                                    # Corrigir: usar o nome do player
                                    action.triggered.connect(lambda checked, gn=group_name: self.move_character_to_group(data["player"].name, current_group, gn))
                                    move_menu.addAction(action)
                        
                        # Opção para criar novo grupo
                        move_menu.addSeparator()
                        new_group_action = QAction("Novo Grupo...", self)
                        new_group_action.triggered.connect(lambda: self.create_and_move_to_new_group(data))
                        move_menu.addAction(new_group_action)
                    
                    elif data["type"] == "group":
                        # Menu para grupos
                        add_char_action = QAction("Adicionar Personagem", self)
                        add_char_action.triggered.connect(lambda: self.add_character_to_group(data["name"]))
                        context_menu.addAction(add_char_action)
                    
                    context_menu.addSeparator()
                    remove_action = QAction("Remover", self)
                    remove_action.triggered.connect(lambda: self.remove_item(data))
                    context_menu.addAction(remove_action)
        
        # Opções gerais (sempre disponíveis)
        context_menu.addSeparator()
        new_char_action = QAction("Novo Personagem", self)
        new_char_action.triggered.connect(self.add_new_character)
        context_menu.addAction(new_char_action)
        
        new_group_action = QAction("Novo Grupo", self)
        new_group_action.triggered.connect(self.add_new_group)
        context_menu.addAction(new_group_action)
        
        context_menu.exec(self.mapToGlobal(pos))
    
    def create_and_move_to_new_group(self, character_data):
        """Cria um novo grupo e move o personagem para ele."""
        group_name, ok = QInputDialog.getText(self, "Novo Grupo", "Nome do grupo:")
        if ok and group_name.strip():
            group_name = group_name.strip()
            current_group = character_data.get("group", "Sem Grupo")
            if current_group is None:
                current_group = "Sem Grupo"
            self.move_character_to_group(character_data["name"], current_group, group_name)
    
    def add_character_to_group(self, group_name):
        """Adiciona um novo personagem a um grupo específico."""
        char_name, ok = QInputDialog.getText(self, "Novo Personagem", "Nome do personagem:")
        if ok and char_name.strip():
            self.add_character(char_name.strip(), group_name)
    
    def add_new_character(self):
        """Adiciona um novo personagem no nível raiz."""
        char_name, ok = QInputDialog.getText(self, "Novo Personagem", "Nome do personagem:")
        if ok and char_name.strip():
            self.add_character(char_name.strip())
    
    def add_new_group(self):
        """Adiciona um novo grupo."""
        group_name, ok = QInputDialog.getText(self, "Novo Grupo", "Nome do grupo:")
        if ok and group_name.strip():
            self.create_group(group_name.strip())
    
    def remove_selected_item(self):
        """Remove o item selecionado."""
        current_index = self.tree_view.currentIndex()
        if current_index.isValid():
            item = self.model.itemFromIndex(current_index)
            if item:
                data = item.data(Qt.ItemDataRole.UserRole)
                if data:
                    reply = QMessageBox.question(
                        self, 
                        "Remover Item", 
                        f"Tem certeza que deseja remover '{data['name']}'?",
                        QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                        QMessageBox.StandardButton.No
                    )
                    if reply == QMessageBox.StandardButton.Yes:
                        self.remove_item(data)
    
    def refresh_list(self):
        """Atualiza a lista (recarrega os dados)."""
        self.load_data()

    # Métodos de compatibilidade com a versão anterior
    def mapToGlobal(self, pos):
        return self.tree_view.mapToGlobal(pos)

    def currentItem(self):
        """Retorna o item atual selecionado."""
        current_index = self.tree_view.currentIndex()
        if current_index.isValid():
            return self.model.itemFromIndex(current_index)
        return None

    def clear(self):
        """Limpa todos os dados."""
        self.data = {"Sem Grupo": []}
        self.load_data()
        
    def addItem(self, item_name):
        """Compatibilidade: adiciona um item como personagem."""
        self.add_character(item_name)
    
    def set_item_clicked(self, callback):
        """Compatibilidade: define callback para clique."""
        self.itemSelected.connect(callback)