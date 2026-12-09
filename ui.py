from PySide6.QtWidgets import QApplication, QButtonGroup, QFileDialog, QItemDelegate, QListView, QRadioButton, QSizePolicy, QStackedWidget, QTableWidget, QWidget, QMainWindow, QVBoxLayout, QHBoxLayout, QComboBox, QLineEdit, QPushButton, QPlainTextEdit, QSplitter, QTabWidget, QLabel, QStyledItemDelegate, QTextBrowser, QToolBar
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtGui import Qt, QFont, QFontMetrics, QAction, QColor, QPalette
import components
from components.dynamic_syntax_highlighter import DynamicHighlighter
from components.files_table import FilesTable
from components.table import Table
import service
from components.syntax_highlighter import JsonHighlighter
from qasync import asyncSlot
from PySide6.QtGui import QIcon
from PySide6.QtCore import QTimer, Qt
from components.code_editor import CodeEditor
from stylesheet import load_stylesheet
from utils.http_status_codes import HTTP_STATUS_CODES
from utils.formatter import format_response
import traceback
from config import config
from pathlib import Path
import darkdetect
import os
import re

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

        self.toggle_mode_button_action = QAction("Light mode", self)
        self.toggle_mode_button_action.triggered.connect(self.toggle_mode)

        # spacer added to push the toggle button to the right side of the toolbar
        spacer = QWidget()
        spacer.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        toolbar.addWidget(spacer)

        toolbar.addAction(self.toggle_mode_button_action)
        self.theme_btn = toolbar.widgetForAction(self.toggle_mode_button_action)
        self.theme_btn.setObjectName("toggle_mode_button")

        self.combo_box = QComboBox(self)
        self.combo_box.setObjectName("method_selector")
        self.combo_box.setView(QListView())
        # self.combo_box.setItemDelegate(QItemDelegate(self.combo_box))
        self.combo_box.addItem("GET")
        self.combo_box.addItem("POST")
        self.combo_box.addItem("PUT")
        self.combo_box.addItem("DELETE")

        self.line_edit = QLineEdit(self)
        self.line_edit.setObjectName("url_input")
        self.line_edit.setPlaceholderText("Enter URL")

        self.send_button = QPushButton("Send  ")
        self.send_button.setObjectName("send_button")
        # self.icon_manager.register("send", self.send_button, "send")
        # self.send_button.setIcon(QIcon(MaterialIcon("send")))
        # self.send_button.setLayoutDirection(Qt.RightToLeft)
        self.send_button.clicked.connect(self.button_clicked)

        # left section
        top_layout = QHBoxLayout()
        top_layout.addWidget(self.combo_box)
        top_layout.addWidget(self.line_edit)
        top_layout.addWidget(self.send_button)

        self.header_input = Table(editable=True)
        # self.header_input.setObjectName("header_input")
        self.body_input_raw_editor = CodeEditor()
        metrics = QFontMetrics(self.header_input.font())
        self.body_input_raw_editor.setTabStopDistance(4 * metrics.horizontalAdvance(' '))
        self.body_input_raw_editor.setFont(QFont(config["fixed_width_font"]))

        body_tab = QWidget()
        body_tab_layout = QVBoxLayout(body_tab)
        body_tab_layout.setContentsMargins(0, 0, 0, 0)

        self.body_content_urlencoded_table = Table(editable=True)


        form_data_layout_widget = QWidget()
        form_data_layout = QVBoxLayout(form_data_layout_widget)

        form_fields_label = QLabel("Form Fields")
        form_fields_label.setObjectName("form_fields_label")
        self.body_content_formdata_table = Table(editable=True)
        fields_label = QLabel("Files")
        fields_label.setObjectName("file_fields_label")
        self.body_content_files_table = FilesTable()
        form_data_layout.addWidget(form_fields_label)
        form_data_layout.addWidget(self.body_content_formdata_table)
        form_data_layout.addWidget(fields_label)
        form_data_layout.addWidget(self.body_content_files_table)

        binary_file_layout_widget = QWidget()
        binary_file_layout = QVBoxLayout(binary_file_layout_widget)
        binary_file_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.body_content_binary_file_path = QLabel("No file selected")
        self.body_content_binary_file_path.setObjectName("binary_file_path_label")
        select_file_button = QPushButton("Select File")
        select_file_button.setObjectName("select_file_button")
        select_file_button.clicked.connect(self.select_binary_file)
        binary_file_layout.addWidget(self.body_content_binary_file_path)
        binary_file_layout.addWidget(select_file_button)

        self.body_content_type_tab_widget = QTabWidget()
        self.body_content_type_tab_widget.setObjectName("body_content_type_tab_widget")
        self.body_content_type_tab_widget.setDocumentMode(True)
        self.body_content_type_tab_widget.addTab(QStackedWidget(), "none")
        self.body_content_type_tab_widget.addTab(form_data_layout_widget, "form-data")
        self.body_content_type_tab_widget.addTab(self.body_content_urlencoded_table, "urlencoded")
        self.body_content_type_tab_widget.addTab(binary_file_layout_widget, "binary")
        self.body_content_type_tab_widget.addTab(self.body_input_raw_editor, "raw")

        self.raw_content_type_selector = QComboBox()
        self.raw_content_type_selector.setView(QListView())
        self.raw_content_type_selector.setObjectName("raw_content_type_selector")
        self.raw_content_type_selector.addItems(["json", "html", "xml", "text"])
        self.raw_content_type_selector.hide()
        self.raw_body_content_highlighter = DynamicHighlighter(self.body_input_raw_editor.document(), self.dark_mode)
        self.raw_content_type_selector.currentTextChanged.connect(self.on_raw_content_type_changed)
        self.raw_content_type_selector.setObjectName("raw_content_type_selector")

        self.body_content_type_tab_widget.currentChanged.connect(self.body_content_type_tab_widget_changed)

        self.body_content_type_tab_widget.setCornerWidget(self.raw_content_type_selector, Qt.BottomRightCorner)
        body_tab_layout.addWidget(self.body_content_type_tab_widget)

        central_layout = QSplitter(Qt.Horizontal)

        request_tab_widget = QTabWidget()
        request_tab_widget.setObjectName("request_tab_widget")

        request_tab_widget.addTab(self.header_input, "Headers")
        request_tab_widget.addTab(body_tab, "Body")
        central_layout.addWidget(request_tab_widget)

        # right section

        self.status_label = QLabel("")
        self.status_label.setObjectName("status_label")
        self.size_label = QLabel("")
        self.size_label.setObjectName("status_label")
        self.time_label = QLabel("")
        self.time_label.setObjectName("status_label")
      
        self.response_viewer = CodeEditor()
        metrics = QFontMetrics(self.response_viewer.font())
        self.response_viewer.setTabStopDistance(4 * metrics.horizontalAdvance(' '))
        self.response_viewer.setFont(QFont(config["fixed_width_font"]))
        self.response_viewer.setReadOnly(True)
        
        # Dynamic highlighter setup
        self.response_viewer_highlighter = DynamicHighlighter(
            self.response_viewer.document(),
            self.dark_mode
        )
        
        self.response_header_editor = Table(editable=False)

        self.response_preview = QWebEngineView()
        
        # setting blank html to avoid window flicker
        self.response_preview.setHtml("<p></p>")

        response_tab_widget = QTabWidget()
        response_tab_widget.setObjectName("response_tab_widget")
        

        response_tab_widget.addTab(self.response_viewer, "Response")
        response_tab_widget.addTab(self.response_header_editor, "Headers")
        response_tab_widget.addTab(self.response_preview, "Preview")
        
        central_layout.addWidget(response_tab_widget)
        central_layout.setStretchFactor(0, 1)
        central_layout.setStretchFactor(1, 1)
        central_layout.setSizes([500, 500])

        outer_layout = QVBoxLayout()
        outer_layout.addLayout(top_layout)
        outer_layout.addWidget(central_layout)


        container = QWidget()
        container.setLayout(outer_layout)
        
        
        self.setCentralWidget(container)
        self.status_bar = self.statusBar()

    def toggle_mode(self):
        # hints = QApplication.instance().styleHints()
    
        app = QApplication.instance()
        # base_dir = os.path.dirname(os.path.abspath(components.__file__))
        # project_dir = os.path.dirname(base_dir)
        # qss_path = os.path.join(base_dir, "style.qss")

        # if self.dark_mode:
        #     # hints.setColorScheme(Qt.ColorScheme.Light)
        #     qss_path = os.path.join(base_dir, "style.qss")
        #     # self.toggle_mode_button_action.setIcon(self.dark_icon)
        # else:
        #     # hints.setColorScheme(Qt.ColorScheme.Dark)
        #     qss_path = os.path.join(base_dir, "style_dark.qss")
        #     # self.toggle_mode_button_action.setIcon(self.light_icon)

        # with open(qss_path, "r") as f:
        #     stylesheet = f.read()
        #     public_dir = os.path.join(project_dir, "public").replace("\\", "/")
        #     # Resolve SVG paths relative to the project directory
        #     stylesheet = re.sub(
        #         r'url\(["\']?public/',
        #         lambda match: f'url("{public_dir}/',
        #         stylesheet
        #     )
        #     app.setStyleSheet(stylesheet)

        self.dark_mode = not self.dark_mode
        app.setStyleSheet(load_stylesheet(dark_mode=self.dark_mode))
        self.response_viewer_highlighter.set_theme(self.dark_mode)
        self.raw_body_content_highlighter.set_theme(self.dark_mode)
        # self.icon_manager.set_theme(self.dark_mode)
        # self.response_viewer_highlighter.dark_mode = self.dark_mode
        # self.response_viewer_highlighter.rehighlight()
        # self.raw_body_content_highlighter.dark_mode = self.dark_mode
        # self.raw_body_content_highlighter.rehighlight()
        # self.body_input_raw_editor.update()
        # self.body_input_raw_editor.lineNumberArea.update()



    @asyncSlot()
    async def button_clicked(self):
        self.send_button.setDisabled(True)
        try:
            body_content = None
            files = None
            if self.body_content_type_tab_widget.currentIndex() == 1:  # form-data
                body_content = self.body_content_formdata_table.get_data()
                files_content = self.body_content_files_table.get_data()
                
                files = {key: open(value, 'rb') for key, value in files_content.items() if value}
                
            elif self.body_content_type_tab_widget.currentIndex() == 2:  # urlencoded
                body_content = self.body_content_urlencoded_table.get_data()

            elif self.body_content_type_tab_widget.currentIndex() == 3:  # binary
                file_path = self.body_content_binary_file_path.text()
                if file_path and file_path != "No file selected":
                    files = {"file": open(file_path, 'rb')}

            elif self.body_content_type_tab_widget.currentIndex() == 4:  # raw
                body_content = self.body_input_raw_editor.toPlainText()

            result = await service.invoke(url=self.line_edit.text(), method=self.combo_box.currentText(), headers=self.header_input.get_data(), body=body_content, files=files)

            color = "white"
            if result["status"] >= 100 and result["status"] < 200:
                color = "#0078d7"
            elif result["status"] >= 200 and result["status"] < 300:
                color = "#0d9c41"
            elif result["status"] >= 300 and result["status"] < 400:
                color = "#ffa500"
            else:
                color = "#ff0000"

            self.response_header_editor.set_data(result["headers"])
            self.response_viewer.setPlainText(format_response(str(result["content"]), result["headers"]["content-type"]))
            self.response_viewer_highlighter.detect_and_update(str(result["content"]))
            
            if "text/html" in result["headers"]["content-type"]:
                self.response_preview.setHtml(result["content"])
            else:
                self.response_preview.setHtml("<p></p>")
                

            self.status_label.setText(f"Status:&nbsp;&nbsp;&nbsp;<span style='color: {color}'>{str(result['status'])} {HTTP_STATUS_CODES[result['status']]}</span>")
            self.size_label.setText(f"Size:&nbsp;&nbsp;&nbsp;<span style='color: {color}'>{str(result['size'])} bytes</span>")
            self.time_label.setText(f"Time:&nbsp;&nbsp;&nbsp;<span style='color: {color}'>{str(result['time'])} ms</span>")

            self.status_bar.addPermanentWidget(self.status_label)
            self.status_bar.addPermanentWidget(self.size_label)
            self.status_bar.addPermanentWidget(self.time_label)

            self.send_button.setDisabled(False)
            self.send_button.setText("Send  ")
        except Exception as e:
            traceback.print_exc()
            self.send_button.setDisabled(False)
            self.send_button.setText("Send  ")

    def on_raw_content_type_changed(self, content_type: str):
        mime_type_mapping = {
            "json": "application/json",
            "html": "text/html",
            "xml": "application/xml",
            "text": "text/plain"
        }
        self.raw_body_content_highlighter.set_language(content_type)

        headers = self.header_input.get_data()
        headers["Content-Type"] = mime_type_mapping.get(content_type, "text/plain")
        self.header_input.set_data(headers)

    def body_content_type_tab_widget_changed(self, index):
        mime_type_mapping = {
            0: "text/plain",  # none
            1: "multipart/form-data",  # form-data  
            2: "application/x-www-form-urlencoded",  # urlencoded
            3: "application/octet-stream",  # binary
            4: "application/json"
        }
        self.raw_content_type_selector.setVisible(index == 4)
        headers = self.header_input.get_data()

        # not setting content-type for form-data as it will be automatically set by the requests library with the correct boundary
        if index != 1 and index != 0:
            headers["Content-Type"] = mime_type_mapping.get(index, "text/plain")
            self.header_input.set_data(headers)
        else:
            if "Content-Type" in headers:
                del headers["Content-Type"]
            self.header_input.set_data(headers)

    def select_binary_file(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Select Binary File")
        if file_path:
            self.body_content_binary_file_path.setText(file_path)