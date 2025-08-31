from PyQt6.QtWidgets import QMenuBar, QMessageBox
import webbrowser

from gui.dialogs.keys_dialog import KeysDialog

from gui.dialogs.help_dialog import HelpDialog


class MenuBarWidget(QMenuBar):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()

    def init_ui(self):
        # Crie as ações do menu
        settings_menu = self.addMenu("Configurações")
        about_menu = self.addMenu("Sobre")

        # Adicione ações aos menus
        settings_menu.addAction("Teclas").triggered.connect(self._open_keys_dialog)
        settings_menu.addAction("Ponteiros de Memória").setDisabled(True)

        about_menu.addAction("Ajuda").triggered.connect(self._open_help_page)
        about_menu.addSeparator()
        about_menu.addAction("Doações").triggered.connect(self._open_donate_page)
        about_menu.addAction("GitHub").triggered.connect(self._open_github_repository)
        about_menu.addAction("Youtube").triggered.connect(self._open_youtube_page)
        about_menu.addSeparator()
        about_menu.addAction("Sobre o Ramora").triggered.connect(self._open_about_form)

    def _open_keys_dialog(self):
        dlg = KeysDialog(self)
        dlg.exec()

    def _open_about_form(self):
        QMessageBox.information(
            self,
            "Sobre o RamoraBOT",
            (
                "RamoraBOT\n"
                "Fork do projeto original T-R0XX de Tony Rogério.\n\n"
                "Esta versão traz atualizações visuais, correções e novas funcionalidades, "
                "mantendo a base sólida do bot para Talisman Online Ver.6139.\n\n"
                "Projeto original: github.com/eudivanmelo/RamoraBOT\n"
                "Canal do autor: youtube.com/@tonyr0xx\n"
                "Site: tonyrogerio.com.br\n\n"
                "Se você gosta deste projeto, considere apoiar o trabalho do autor original!"
            )
        )

    def _open_help_page(self):
        dlg = HelpDialog(self)
        dlg.exec()

    def _open_github_repository(self):
        webbrowser.open("https://github.com/eudivanmelo/RamoraBOT")

    def _open_youtube_page(self):
        webbrowser.open("https://www.youtube.com/@tonyr0xx/videos")

    def _open_donate_page(self):
        webbrowser.open("https://tonyrogerio.com.br/donations")