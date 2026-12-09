import os
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import Qt
import darkdetect
import sys
from qasync import QEventLoop
import asyncio
from PySide6.QtCore import Qt
from PySide6.QtGui import Qt
from stylesheet import load_stylesheet
from ui import MainWindow
import components
# import hupper


def create_app():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")

    # base_dir = os.path.dirname(os.path.abspath(components.__file__))
    # project_dir = os.path.dirname(base_dir)
    # qss_path = os.path.join(base_dir, "style.qss")

    is_dark = darkdetect.isDark()

    app.setStyleSheet(load_stylesheet(dark_mode=is_dark))

    # if is_dark:
        # qss_path = os.path.join(base_dir, "style_dark.qss")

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

    window = MainWindow(dark_mode=is_dark)
    window.setObjectName("MainWindow")
    window.show()

    loop = QEventLoop(app)
    asyncio.set_event_loop(loop)

    with loop:
        loop.run_forever()

if __name__ == "__main__":
    create_app()
    # reloader = hupper.start_reloader("app.create_app")
