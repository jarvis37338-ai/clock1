from PySide6.QtWidgets import QApplication
from aqua.app import make_icon
app = QApplication([])
make_icon().pixmap(256, 256).save("icon.ico")
