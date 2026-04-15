import sys

import pyqtgraph as pg
import psutil

from PyQt6.QtWidgets import *
from PyQt6.QtCore import *

class Worker(QObject):
    cpu_verisi = pyqtSignal(float)
    ram_verisi = pyqtSignal(float)

    def run(self):
        while True:
            cpu_usage = psutil.cpu_percent(interval=1)
            ram_usage = psutil.virtual_memory().percent
            
            self.cpu_verisi.emit(cpu_usage)
            self.ram_verisi.emit(ram_usage)

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        #Gui
        self.setWindowTitle("Task Manager")
        self.resize(800,600)
        self.setWindowFlags(Qt.WindowType.WindowStaysOnTopHint)

        self.center_widget = QWidget(self)
        self.main_layout = QVBoxLayout(self.center_widget)

        self.cpu_layout = QHBoxLayout()
        self.cpu_label = QLabel("CPU: %0")
        self.cpu_progressbar = QProgressBar()
        self.cpu_progressbar.setTextVisible(False)
        self.cpu_graph = pg.PlotWidget()
        self.cpu_graph.setYRange(0,100)

        self.ram_layout = QHBoxLayout()
        self.ram_label = QLabel("RAM: %0")
        self.ram_progressbar = QProgressBar()
        self.ram_progressbar.setTextVisible(False)
        self.ram_graph = pg.PlotWidget()
        self.ram_graph.setYRange(0,100)

        self.cpu_layout.addWidget(self.cpu_label)
        self.cpu_layout.addWidget(self.cpu_progressbar)
        self.ram_layout.addWidget(self.ram_label)
        self.ram_layout.addWidget(self.ram_progressbar)
        
        
        self.cpu_veriler = [0] * 60
        self.cpu_cizgi = self.cpu_graph.plot(self.cpu_veriler, pen="g")
        self.ram_veriler = [0] * 60
        self.ram_cizgi = self.ram_graph.plot(self.ram_veriler, pen="g")

        self.main_layout.addLayout(self.cpu_layout)
        self.main_layout.addWidget(self.cpu_graph)
        self.main_layout.addLayout(self.ram_layout)
        self.main_layout.addWidget(self.ram_graph)

        self.center_widget.setLayout(self.main_layout)
        self.setCentralWidget(self.center_widget)

        #Thread
        self.worker = Worker()
        self.kanal = QThread()

        self.worker.moveToThread(self.kanal)

        self.worker.cpu_verisi.connect(self.cpu_arayuz_guncelle)
        self.worker.ram_verisi.connect(self.ram_arayuz_guncelle)

        self.kanal.started.connect(self.worker.run)
        self.kanal.start()

    def cpu_arayuz_guncelle(self, cpu_value):
        self.cpu_label.setText(f"CPU: %{cpu_value}")
        self.cpu_progressbar.setValue(int(cpu_value))
        self.cpu_veriler.append(cpu_value)
        self.cpu_veriler.pop(0)
        self.cpu_cizgi.setData(self.cpu_veriler)
        if cpu_value >= 80:
            self.cpu_progressbar.setStyleSheet("QProgressBar::chunk { background-color: red; }")
            self.cpu_cizgi.setPen("r")
        elif cpu_value >=50:
            self.cpu_progressbar.setStyleSheet("QProgressBar::chunk { background-color: yellow; }")
            self.cpu_cizgi.setPen("y")
        else:
            self.cpu_progressbar.setStyleSheet("QProgressBar::chunk { background-color: green; }")
            self.cpu_cizgi.setPen("g")

    def ram_arayuz_guncelle(self, ram_value):
        self.ram_label.setText(f"RAM: %{ram_value}")
        self.ram_progressbar.setValue(int(ram_value))
        self.ram_veriler.append(ram_value)
        self.ram_veriler.pop(0)
        self.ram_cizgi.setData(self.ram_veriler)
        if ram_value >= 80:
            self.ram_progressbar.setStyleSheet("QProgressBar::chunk { background-color: red; }")
            self.ram_cizgi.setPen("r")
        elif ram_value >=50:
            self.ram_progressbar.setStyleSheet("QProgressBar::chunk { background-color: yellow; }")
            self.ram_cizgi.setPen("y")
        else:
            self.ram_progressbar.setStyleSheet("QProgressBar::chunk { background-color: green; }")
            self.ram_cizgi.setPen("g")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())