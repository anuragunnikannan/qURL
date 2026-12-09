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

    is_dark = darkdetect.isDark()

    app.setStyleSheet(load_stylesheet(dark_mode=is_dark))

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
