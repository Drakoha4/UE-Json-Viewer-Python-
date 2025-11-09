# main.py
import sys
import os
from PyQt5.QtWidgets import QApplication

# Добавляем текущую директорию в путь для импортов
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from ui.main_window import MaterialViewer
from utils.config import Config

def main():
    app = QApplication(sys.argv)
    
    # Создаем папки если нужно
    os.makedirs('outputs', exist_ok=True)
    
    viewer = MaterialViewer()
    viewer.show()
    
    # Загрузка файла из аргументов командной строки
    if len(sys.argv) > 1:
        viewer.load_material_file(sys.argv[1])
    
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()