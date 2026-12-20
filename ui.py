from PySide6.QtWidgets import QApplication, QSizePolicy, QWidget, QMainWindow, QTabWidget, QToolBar
from PySide6.QtGui import QAction
from components.request_tab import RequestTab
from stylesheet import load_stylesheet

class MainWindow(QMainWindow):
    def __init__(self, dark_mode):
        super().__init__()
        self.setWindowTitle("qURL")

        screen = QApplication.primaryScreen().availableGeometry()
        width = screen.width() * 0.6
        height = screen.height() * 0.6
        
        self.resize(width, height)

        self.dark_mode = dark_mode

        toolbar = QToolBar("My main toolbar")
        toolbar.setObjectName("main_toolbar")
        toolbar.setMovable(False)
        self.addToolBar(toolbar)

        self.add_new_tab_action = QAction("New Tab", self)
        self.add_new_tab_action.triggered.connect(self.add_request_tab)
        toolbar.addAction(self.add_new_tab_action)
        self.add_new_tab_btn = toolbar.widgetForAction(self.add_new_tab_action)
        self.add_new_tab_btn.setObjectName("add_new_tab_button")




        # spacer added to push the toggle button to the right side of the toolbar
        spacer = QWidget()
        spacer.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        toolbar.addWidget(spacer)

        self.toggle_mode_button_action = QAction("Light mode", self)
        self.toggle_mode_button_action.triggered.connect(self.toggle_mode)
        toolbar.addAction(self.toggle_mode_button_action)
        self.theme_btn = toolbar.widgetForAction(self.toggle_mode_button_action)
        self.theme_btn.setObjectName("toggle_mode_button")

        self.request_tabs = QTabWidget()

        self.request_tabs.setTabsClosable(True)
        self.request_tabs.setMovable(True)
        self.request_tabs.setDocumentMode(True)

        self.request_tabs.tabCloseRequested.connect(
            self.close_request_tab
        )

        self.add_request_tab()
        
        # display the tab widget inside MainWindow
        self.setCentralWidget(self.request_tabs)

    def add_request_tab(self):
        request_tab = RequestTab(self.dark_mode)

        index = self.request_tabs.addTab(
            request_tab,
            "Untitled Request"
        )

        self.request_tabs.setCurrentIndex(index)


    def close_request_tab(self, index):
        if self.request_tabs.count() <= 1:
            return

        widget = self.request_tabs.widget(index)

        self.request_tabs.removeTab(index)
        widget.deleteLater()

    def toggle_mode(self):    
        app = QApplication.instance()
        self.dark_mode = not self.dark_mode
        app.setStyleSheet(load_stylesheet(dark_mode=self.dark_mode))
        self.request_tabs.currentWidget().toggle_mode()