"""
NORTHFOX — минималистичный браузер с интерфейсом в духе Firefox + Liquid Glass.
Windows 10/11. Требуется Python 3.10+.

Установка в PowerShell:
    py -m pip install PySide6 PySide6-Addons

Запуск:
    py northfox.py
"""

import sys
from pathlib import Path
from PySide6.QtCore import Qt, QUrl, QSize, QStandardPaths, QSettings
from PySide6.QtGui import QAction, QKeySequence, QFont, QColor
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLineEdit, QToolButton, QTabWidget, QMenu, QLabel, QFrame,
    QStatusBar, QMessageBox, QFileDialog, QDialog, QComboBox,
    QSlider, QPushButton, QDialogButtonBox, QColorDialog, QFormLayout
)
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWebEngineCore import QWebEngineProfile, QWebEngineDownloadRequest


APP_NAME = "Northfox"
HOME_URL = "https://www.google.com"


THEMES = {
    "Aurora Blue": {"background": "#243b91", "accent": "#b9d1ff", "glass": 18},
    "Violet Dream": {"background": "#583b9b", "accent": "#e0c8ff", "glass": 20},
    "Arctic": {"background": "#527c9e", "accent": "#d9f2ff", "glass": 17},
    "Graphite": {"background": "#252a35", "accent": "#c5d3e8", "glass": 15},
    "Rose Quartz": {"background": "#985d83", "accent": "#ffe0f0", "glass": 20},
    "Emerald": {"background": "#245e58", "accent": "#c4fff0", "glass": 18},
}


class ThemeDialog(QDialog):
    def __init__(self, current, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Оформление NORTHFOX")
        self.setMinimumWidth(390)
        self.current = dict(current)
        self.setStyleSheet("""
            QDialog { background: #20283e; color: white; }
            QLabel { color: #f3f6ff; }
            QComboBox, QPushButton {
                color: white; background: rgba(255,255,255,0.12);
                border: 1px solid rgba(255,255,255,0.25);
                border-radius: 9px; padding: 8px;
            }
            QComboBox QAbstractItemView { background: #263354; color: white; }
            QSlider::groove:horizontal { height: 6px; background: #53617f; border-radius: 3px; }
            QSlider::handle:horizontal { background: #dce8ff; width: 16px; margin: -5px 0; border-radius: 8px; }
        """)
        layout = QVBoxLayout(self)
        form = QFormLayout()

        self.preset = QComboBox()
        self.preset.addItems(list(THEMES.keys()) + ["Своя тема"])
        self.preset.setCurrentText("Своя тема")
        for name, theme in THEMES.items():
            if theme["background"].lower() == self.current["background"].lower():
                self.preset.setCurrentText(name)
                break
        self.preset.currentTextChanged.connect(self.load_preset)
        form.addRow("Готовая тема", self.preset)

        self.bg_button = QPushButton()
        self.bg_button.clicked.connect(self.choose_background)
        form.addRow("Основной цвет", self.bg_button)

        self.accent_button = QPushButton()
        self.accent_button.clicked.connect(self.choose_accent)
        form.addRow("Цвет бликов", self.accent_button)

        self.opacity = QSlider(Qt.Orientation.Horizontal)
        self.opacity.setRange(5, 35)
        self.opacity.setValue(int(self.current.get("glass", 18)))
        form.addRow("Насыщенность стекла", self.opacity)

        layout.addLayout(form)
        note = QLabel("Цвета и тема сохраняются автоматически после нажатия «Применить».")
        note.setWordWrap(True)
        note.setStyleSheet("color: rgba(255,255,255,0.65);")
        layout.addWidget(note)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Apply | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.button(QDialogButtonBox.StandardButton.Apply).setText("Применить")
        buttons.button(QDialogButtonBox.StandardButton.Cancel).setText("Отмена")
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        self.refresh_buttons()

    def refresh_buttons(self):
        self.bg_button.setText(self.current["background"])
        self.bg_button.setStyleSheet(
            f"background: {self.current['background']}; color: white; border: 1px solid white; padding: 9px;"
        )
        self.accent_button.setText(self.current["accent"])
        self.accent_button.setStyleSheet(
            f"background: {self.current['accent']}; color: #20283e; border: 1px solid white; padding: 9px;"
        )

    def choose_background(self):
        color = QColorDialog.getColor(QColor(self.current["background"]), self, "Выбери основной цвет")
        if color.isValid():
            self.current["background"] = color.name()
            self.preset.setCurrentText("Своя тема")
            self.refresh_buttons()

    def choose_accent(self):
        color = QColorDialog.getColor(QColor(self.current["accent"]), self, "Выбери цвет бликов")
        if color.isValid():
            self.current["accent"] = color.name()
            self.preset.setCurrentText("Своя тема")
            self.refresh_buttons()

    def load_preset(self, name):
        if name in THEMES:
            self.current = dict(THEMES[name])
            self.opacity.setValue(self.current["glass"])
            self.refresh_buttons()

    def result_theme(self):
        result = dict(self.current)
        result["glass"] = self.opacity.value()
        return result


STYLE = """
* { font-family: "Segoe UI Variable", "Segoe UI", sans-serif; }
QMainWindow { background: #17265b; }
QWidget#chrome {
    background: qlineargradient(x1:0,y1:0,x2:1,y2:1,
        stop:0 #15245f, stop:0.28 #344da9, stop:0.58 #253a91,
        stop:0.82 #5367c2, stop:1 #18275e);
    color: #f7f8ff;
}
QWidget#tabbar { background: transparent; }
QTabWidget::pane { border: 0; background: #ffffff; }
QTabBar { background: transparent; }
QTabBar::tab {
    color: rgba(248,250,255,0.78);
    background: rgba(218,229,255,0.10);
    border: 1px solid rgba(255,255,255,0.22);
    border-bottom: 1px solid rgba(255,255,255,0.14);
    border-radius: 15px;
    padding: 9px 17px;
    margin: 3px 4px 2px 0;
    min-width: 105px;
    max-width: 210px;
}
QTabBar::tab:selected {
    color: #ffffff;
    background: rgba(240,245,255,0.24);
    border: 1px solid rgba(255,255,255,0.48);
}
QTabBar::tab:hover:!selected {
    background: rgba(255,255,255,0.18);
}
QLineEdit#address {
    color: #ffffff;
    background: rgba(225,235,255,0.17);
    border: 1px solid rgba(255,255,255,0.42);
    border-radius: 22px;
    padding: 11px 18px;
    selection-background-color: #829fff;
    font-size: 14px;
}
QLineEdit#address:focus {
    background: rgba(238,244,255,0.25);
    border: 1px solid rgba(255,255,255,0.72);
}
QLineEdit#address::placeholder { color: rgba(245,248,255,0.67); }
QToolButton {
    color: #ffffff;
    background: rgba(220,232,255,0.12);
    border: 1px solid rgba(255,255,255,0.20);
    border-radius: 18px;
    padding: 7px 10px;
    font-size: 18px;
}
QToolButton:hover {
    background: rgba(245,248,255,0.25);
    border: 1px solid rgba(255,255,255,0.48);
}
QToolButton:pressed { background: rgba(255,255,255,0.34); }
QLabel#brand {
    color: #ffffff;
    font-size: 14px;
    font-weight: 700;
    letter-spacing: 2px;
    padding: 4px 8px;
}
QLabel#hint {
    color: rgba(246,249,255,0.72);
    font-size: 10px;
    letter-spacing: 1px;
}
QStatusBar {
    background: #17265b;
    color: rgba(245,248,255,0.78);
    border-top: 1px solid rgba(255,255,255,0.16);
}
QMenu {
    background: rgba(36,48,100,245);
    color: white;
    border: 1px solid rgba(255,255,255,0.3);
    border-radius: 12px;
    padding: 6px;
}
QMenu::item { padding: 8px 24px; border-radius: 7px; }
QMenu::item:selected { background: rgba(255,255,255,0.18); }
"""


class BrowserTab(QWidget):
    def __init__(self, browser):
        super().__init__()
        self.browser = browser
        self.view = QWebEngineView(self)
        self.view.setUrl(QUrl(HOME_URL))
        self.view.titleChanged.connect(self.update_title)
        self.view.urlChanged.connect(self.update_address)
        self.view.iconChanged.connect(self.update_icon)
        self.view.loadProgress.connect(self.update_progress)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.view)

    def update_title(self, title):
        self.browser.rename_tab(self, title)

    def update_address(self, url):
        if self.browser.current_tab() is self:
            self.browser.address.setText(url.toString())

    def update_icon(self, icon):
        index = self.browser.tabs.indexOf(self)
        if index >= 0 and not icon.isNull():
            self.browser.tabs.setTabIcon(index, icon)

    def update_progress(self, progress):
        if self.browser.current_tab() is self:
            self.browser.statusBar().showMessage(
                f"Загрузка страницы… {progress}%" if progress < 100 else "Готово", 1200
            )


class Northfox(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Northfox")
        self.resize(1440, 900)
        self.setMinimumSize(900, 600)
        self.setStyleSheet(STYLE)
        self.settings = QSettings("Northfox", "Browser")
        self.theme = {
            "background": self.settings.value("theme/background", "#243b91"),
            "accent": self.settings.value("theme/accent", "#b9d1ff"),
            "glass": int(self.settings.value("theme/glass", 18)),
        }
        self.apply_theme()

        self.profile = QWebEngineProfile.defaultProfile()
        self.profile.downloadRequested.connect(self.download_requested)

        root = QWidget()
        root_layout = QVBoxLayout(root)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        chrome = QWidget()
        chrome.setObjectName("chrome")
        chrome_layout = QVBoxLayout(chrome)
        chrome_layout.setContentsMargins(16, 11, 16, 13)
        chrome_layout.setSpacing(9)

        # Верхняя строка
        top = QHBoxLayout()
        top.setSpacing(8)
        brand = QLabel("NORTHFOX")
        brand.setObjectName("brand")
        top.addWidget(brand)
        top.addStretch(1)

        self.private_label = QLabel("PRIVATE-READY")
        self.private_label.setObjectName("hint")
        top.addWidget(self.private_label)
        chrome_layout.addLayout(top)

        # Вкладки
        self.tabs = QTabWidget()
        self.tabs.setObjectName("tabbar")
        self.tabs.setDocumentMode(True)
        self.tabs.setMovable(True)
        self.tabs.setTabsClosable(True)
        self.tabs.tabCloseRequested.connect(self.close_tab)
        self.tabs.currentChanged.connect(self.tab_changed)
        self.tabs.setElideMode(Qt.TextElideMode.ElideRight)
        chrome_layout.addWidget(self.tabs)

        # Панель навигации
        nav = QHBoxLayout()
        nav.setSpacing(5)
        self.back_btn = self.tool("‹", "Назад", lambda: self.current_view().back())
        self.forward_btn = self.tool("›", "Вперёд", lambda: self.current_view().forward())
        self.reload_btn = self.tool("↻", "Обновить", self.reload_page)
        self.home_btn = self.tool("⌂", "Домой", lambda: self.current_view().setUrl(QUrl(HOME_URL)))
        nav.addWidget(self.back_btn)
        nav.addWidget(self.forward_btn)
        nav.addWidget(self.reload_btn)
        nav.addWidget(self.home_btn)

        self.address = QLineEdit()
        self.address.setObjectName("address")
        self.address.setPlaceholderText("Поиск или адрес сайта")
        self.address.returnPressed.connect(self.navigate)
        nav.addWidget(self.address, 1)

        self.bookmark_btn = self.tool("☆", "Добавить закладку", self.add_bookmark)
        self.new_tab_btn = self.tool("+", "Новая вкладка", self.new_tab)
        self.theme_btn = self.tool("◐", "Настроить тему и цвета", self.open_theme_dialog)
        self.menu_btn = self.tool("⋯", "Меню браузера", self.show_browser_menu)
        nav.addWidget(self.bookmark_btn)
        nav.addWidget(self.theme_btn)
        nav.addWidget(self.new_tab_btn)
        nav.addWidget(self.menu_btn)
        chrome_layout.addLayout(nav)

        root_layout.addWidget(chrome)
        self.setCentralWidget(root)
        self.setStatusBar(QStatusBar())

        self.create_actions()
        self.new_tab()

    def tool(self, text, tip, callback):
        button = QToolButton()
        button.setText(text)
        button.setToolTip(tip)
        button.setCursor(Qt.CursorShape.PointingHandCursor)
        button.clicked.connect(callback)
        return button

    def current_tab(self):
        widget = self.tabs.currentWidget()
        return widget if isinstance(widget, BrowserTab) else None

    def current_view(self):
        tab = self.current_tab()
        return tab.view if tab else None

    def new_tab(self, url=None):
        tab = BrowserTab(self)
        index = self.tabs.addTab(tab, "Новая вкладка")
        self.tabs.setCurrentIndex(index)
        if url:
            tab.view.setUrl(QUrl(url))
        self.address.setText(url or HOME_URL)
        tab.view.setFocus()

    def close_tab(self, index):
        if self.tabs.count() == 1:
            self.current_view().setUrl(QUrl(HOME_URL))
            return
        widget = self.tabs.widget(index)
        self.tabs.removeTab(index)
        widget.deleteLater()

    def rename_tab(self, tab, title):
        index = self.tabs.indexOf(tab)
        if index >= 0:
            self.tabs.setTabText(index, (title or "Новая вкладка")[:26])

    def tab_changed(self, index):
        tab = self.current_tab()
        if tab:
            self.address.setText(tab.view.url().toString())

    def navigate(self):
        text = self.address.text().strip()
        if not text:
            return
        if " " in text or "." not in text.split("/")[0]:
            url = "https://www.google.com/search?q=" + QUrl.toPercentEncoding(text).data().decode()
        else:
            url = text if "://" in text else "https://" + text
        self.current_view().setUrl(QUrl(url))

    def reload_page(self):
        view = self.current_view()
        if view:
            view.reload()

    def add_bookmark(self):
        view = self.current_view()
        if not view:
            return
        path = Path.home() / "Northfox" / "bookmarks.txt"
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as file:
            file.write(f"{view.title()}\t{view.url().toString()}\n")
        self.statusBar().showMessage("Закладка сохранена", 2500)

    def download_requested(self, download):
        suggested = download.downloadFileName() or "download"
        folder = QStandardPaths.writableLocation(QStandardPaths.StandardLocation.DownloadLocation)
        path, _ = QFileDialog.getSaveFileName(self, "Сохранить файл", str(Path(folder) / suggested))
        if not path:
            download.cancel()
            return
        download.setDownloadDirectory(str(Path(path).parent))
        download.setDownloadFileName(Path(path).name)
        download.accept()
        self.statusBar().showMessage(f"Загрузка: {Path(path).name}", 5000)

    def show_browser_menu(self):
        menu = QMenu(self)
        menu.addAction("Новая вкладка", self.new_tab)
        menu.addAction("Настроить тему и цвета", self.open_theme_dialog)
        menu.addAction("История", self.show_history)
        menu.addAction("Закладки", self.show_bookmarks)
        menu.addSeparator()
        menu.addAction("Увеличить масштаб", lambda: self.zoom(0.1))
        menu.addAction("Уменьшить масштаб", lambda: self.zoom(-0.1))
        menu.addAction("Сбросить масштаб", lambda: self.current_view().setZoomFactor(1.0))
        menu.addSeparator()
        menu.addAction("О Northfox", self.about)
        menu.addAction("Выход", self.close)
        menu.exec(self.menu_btn.mapToGlobal(self.menu_btn.rect().bottomLeft()))

    def open_theme_dialog(self):
        dialog = ThemeDialog(self.theme, self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.theme = dialog.result_theme()
            self.settings.setValue("theme/background", self.theme["background"])
            self.settings.setValue("theme/accent", self.theme["accent"])
            self.settings.setValue("theme/glass", self.theme["glass"])
            self.apply_theme()
            self.statusBar().showMessage("Тема сохранена", 2500)

    def apply_theme(self):
        bg = QColor(self.theme["background"])
        accent = QColor(self.theme["accent"])
        glass = max(5, min(35, int(self.theme.get("glass", 18))))
        r, g, b = bg.red(), bg.green(), bg.blue()
        ar, ag, ab = accent.red(), accent.green(), accent.blue()
        # Адаптируем оттенки фона из выбранного пользователем цвета.
        deep = QColor(max(0, int(r * .48)), max(0, int(g * .48)), max(0, int(b * .58))).name()
        mid = QColor(min(255, int(r * 1.18)), min(255, int(g * 1.18)), min(255, int(b * 1.18))).name()
        self.setStyleSheet(STYLE + f"""
            QMainWindow {{ background: {deep}; }}
            QWidget#chrome {{
                background: qlineargradient(x1:0,y1:0,x2:1,y2:1,
                    stop:0 {deep}, stop:0.32 {bg.name()},
                    stop:0.72 {mid}, stop:1 {deep});
            }}
            QTabBar::tab {{
                background: rgba({ar},{ag},{ab},{glass});
                border: 1px solid rgba(255,255,255,0.25);
            }}
            QTabBar::tab:selected {{
                background: rgba({ar},{ag},{ab},{min(90, glass + 35)});
                border: 1px solid rgba(255,255,255,0.62);
            }}
            QLineEdit#address {{
                background: rgba({ar},{ag},{ab},{glass + 5});
                border: 1px solid rgba(255,255,255,0.42);
            }}
            QLineEdit#address:focus {{
                background: rgba({ar},{ag},{ab},{min(100, glass + 25)});
                border: 1px solid {accent.name()};
            }}
            QToolButton {{
                background: rgba({ar},{ag},{ab},{max(8, glass - 4)});
            }}
            QToolButton:hover {{
                background: rgba({ar},{ag},{ab},{min(100, glass + 20)});
                border: 1px solid {accent.name()};
            }}
            QStatusBar {{ background: {deep}; }}
        """)

    def show_history(self):
        history = self.profile.historyUrlSchemeHandler if hasattr(self.profile, "historyUrlSchemeHandler") else None
        QMessageBox.information(self, "История", "История посещений хранится движком Chromium.\nПолноценная панель истории будет добавлена в следующей версии.")

    def show_bookmarks(self):
        path = Path.home() / "Northfox" / "bookmarks.txt"
        if not path.exists():
            QMessageBox.information(self, "Закладки", "Пока нет сохранённых закладок.")
            return
        QMessageBox.information(self, "Закладки", path.read_text(encoding="utf-8")[-5000:])

    def zoom(self, delta):
        view = self.current_view()
        if view:
            view.setZoomFactor(max(0.5, min(2.0, view.zoomFactor() + delta)))

    def about(self):
        QMessageBox.about(
            self, "О Northfox",
            "Northfox 1.0\n\nЛёгкий настольный браузер с интерфейсом в стиле Firefox и Liquid Glass.\nДвижок страниц: Chromium / Qt WebEngine."
        )

    def create_actions(self):
        shortcuts = [
            ("Ctrl+T", self.new_tab),
            ("Ctrl+W", lambda: self.close_tab(self.tabs.currentIndex())),
            ("Ctrl+L", lambda: self.address.setFocus()),
            ("Ctrl+R", self.reload_page),
            ("Alt+Left", lambda: self.current_view().back()),
            ("Alt+Right", lambda: self.current_view().forward()),
            ("Ctrl+Plus", lambda: self.zoom(0.1)),
            ("Ctrl+Minus", lambda: self.zoom(-0.1)),
        ]
        for sequence, callback in shortcuts:
            action = QAction(self)
            action.setShortcut(QKeySequence(sequence))
            action.triggered.connect(callback)
            self.addAction(action)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setFont(QFont("Segoe UI", 10))
    window = Northfox()
    window.show()
    sys.exit(app.exec())
