# ui/main_window.py
import sys
import os
import json
from PyQt5.QtWidgets import (QMainWindow, QVBoxLayout, QHBoxLayout, QWidget, 
                             QTreeWidget, QTreeWidgetItem, QTextEdit, QSplitter, 
                             QTabWidget, QLabel, QStatusBar, QToolBar, QAction, 
                             QFileDialog, QMessageBox, QComboBox, QApplication)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
from ui.theme_manager import ThemeManager
from utils.config import Config

# Добавляем путь для импорта core модулей
current_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(current_dir)
sys.path.append(os.path.join(current_dir, 'core'))

try:
    from core.material_parser import UEMaterialParser
    from ui.graph_view import MaterialGraphView
    from ui.properties_panel import PropertiesPanel
    from ui.pins_view import MaterialPinsView
    from ui.connections_graph import ConnectionsGraphView
except ImportError as e:
    print(f"Import error: {e}")
    # Создаем заглушки для отсутствующих классов
    class UEMaterialParser:
        def __init__(self):
            pass
        def load_from_file(self, file_path):
            return False
        def get_material_summary(self):
            return {'name': 'Unknown', 'class': '', 'blend_mode': '', 'shading_model': '', 'two_sided': False, 'stats': {}}
    
    class MaterialGraphView(QWidget):
        def __init__(self):
            super().__init__()
            self.setLayout(QVBoxLayout())
            self.layout().addWidget(QLabel("Graph view will be here"))
        
        def display_material_graph(self, material_parser):
            pass
    
    class PropertiesPanel(QTreeWidget):
        def __init__(self):
            super().__init__()
            self.setHeaderLabels(["Свойство", "Значение"])
        
        def display_material_info(self, material_parser):
            pass
    
    class MaterialPinsView(QWidget):
        def __init__(self):
            super().__init__()
            layout = QVBoxLayout()
            self.setLayout(layout)
            layout.addWidget(QLabel("Pins view will be here"))
        
        def display_pins_connections(self, material_parser):
            pass
    
    class ConnectionsGraphView(QWidget):
        def __init__(self):
            super().__init__()
            layout = QVBoxLayout()
            self.setLayout(layout)
            layout.addWidget(QLabel("Connections graph will be here"))
        
        def display_connections_graph(self, material_parser):
            pass


class MaterialViewer(QMainWindow):
    def __init__(self):
        super().__init__()
        self.config = Config()
        self.current_theme = "dark"  # По умолчанию темная тема
        self.material_parser = None
        self.current_file_path = None
        self.init_ui()
        
    def init_ui(self):
        self.setWindowTitle("UE Material JSON Viewer")
        self.setGeometry(100, 100, 1400, 900)
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        
        # Создание панели инструментов
        self.create_toolbar()
        
        # Создание основного разделителя
        main_splitter = QSplitter(Qt.Horizontal)
        main_layout.addWidget(main_splitter)
        
        # Левая панель - свойства
        self.properties_panel = PropertiesPanel()
        main_splitter.addWidget(self.properties_panel)
        
        # Правая панель - граф и вкладки
        self.create_right_panel(main_splitter)
        
        # Настройка статусбара
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Готов к загрузке материала")
        
        # Настройка разделителей
        main_splitter.setSizes([400, 1000])
        self.apply_theme()  # Применяем тему после инициализации UI
    
    def create_toolbar(self):
        """Создание панели инструментов"""
        toolbar = QToolBar("Main Toolbar")
        self.addToolBar(toolbar)
        
        # Действие открытия файла
        open_action = QAction("Открыть", self)
        open_action.setShortcut("Ctrl+O")
        open_action.triggered.connect(self.open_material_file)
        toolbar.addAction(open_action)

        toolbar.addSeparator()

        # Переключатель темы
        theme_label = QLabel(" Тема:")
        toolbar.addWidget(theme_label)
        
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["Темная", "Светлая"])
        self.theme_combo.setCurrentText("Темная")
        self.theme_combo.currentTextChanged.connect(self.change_theme)
        toolbar.addWidget(self.theme_combo)

        toolbar.addSeparator()

        # Кнопка сброса масштаба для графа
        reset_zoom_action = QAction("Сброс масштаба", self)
        reset_zoom_action.triggered.connect(self.reset_zoom)
        toolbar.addAction(reset_zoom_action)

    def apply_theme(self):
        """Применение текущей темы"""
        if self.current_theme == "dark":
            self.setPalette(ThemeManager.dark_theme())
            self.setStyleSheet(ThemeManager.get_dark_stylesheet())
        else:
            self.setPalette(ThemeManager.light_theme())
            self.setStyleSheet(ThemeManager.get_light_stylesheet())
    
    def change_theme(self, theme_name):
        """Смена темы"""
        self.current_theme = "dark" if theme_name == "Темная" else "light"
        self.config.set('theme', self.current_theme)
        self.apply_theme()

    def closeEvent(self, event):
        """Сохраняем настройки при закрытии"""
        self.config.set('window_size', [self.width(), self.height()])
        # Сохраняем другие настройки...
        super().closeEvent(event)
    
    def reset_zoom(self):
        """Сброс масштаба для всех графических представлений"""
        if hasattr(self.graph_view, 'reset_zoom'):
            self.graph_view.reset_zoom()
        if hasattr(self.connections_graph, 'reset_zoom'):
            self.connections_graph.reset_zoom()
    
    def create_right_panel(self, parent_splitter):
        """Создание правой панели с вкладками"""
        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)
        
        # Заголовок материала
        self.material_title = QLabel("Материал не загружен")
        self.material_title.setStyleSheet("font-size: 16px; font-weight: bold; padding: 10px;")
        self.material_title.setAlignment(Qt.AlignCenter)
        right_layout.addWidget(self.material_title)
        
        # Вкладки
        self.tab_widget = QTabWidget()
        right_layout.addWidget(self.tab_widget)
        
        # Вкладка графа
        self.graph_view = MaterialGraphView()
        self.tab_widget.addTab(self.graph_view, "Граф материала")
        
        # Вкладка подключений к пинам
        self.pins_view = MaterialPinsView()
        self.tab_widget.addTab(self.pins_view, "Подключения к пинам")
        
        # Вкладка графа подключений
        self.connections_graph = ConnectionsGraphView()
        self.tab_widget.addTab(self.connections_graph, "Граф подключений")
        
        # Вкладка сырого JSON
        self.json_editor = QTextEdit()
        self.json_editor.setFont(QFont("Consolas", 10))
        self.tab_widget.addTab(self.json_editor, "Исходный JSON")
        
        # Вкладка статистики
        self.stats_text = QTextEdit()
        self.stats_text.setReadOnly(True)
        self.tab_widget.addTab(self.stats_text, "Статистика")
        
        parent_splitter.addWidget(right_widget)
    
    def open_material_file(self):
        """Открытие диалога выбора файла материала"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, 
            "Открыть JSON материал UE", 
            "", 
            "JSON Files (*.json);;All Files (*)"
        )
        
        if file_path:
            self.load_material_file(file_path)
    
    def load_material_file(self, file_path):
        """Загрузка файла материала"""
        try:
            print(f"Загрузка файла: {file_path}")
            
            with open(file_path, 'r', encoding='utf-8') as f:
                material_data = json.load(f)
            
            self.current_file_path = file_path
            
            # Определяем имя материала
            if isinstance(material_data, list) and len(material_data) > 0:
                material_name = material_data[0].get('Name', 'Unknown')
            else:
                material_name = material_data.get('Name', 'Unknown')
            
            self.material_title.setText(f"Загружен материал: {material_name}")
            self.json_editor.setText(json.dumps(material_data, indent=2))
            
            # Используем парсер
            self.material_parser = UEMaterialParser()
            success = self.material_parser.load_from_file(file_path)
            
            if success:
                print("Парсер успешно загрузил данные")
                self.display_advanced_info()
            else:
                print("Парсер не смог загрузить данные")
                self.display_basic_info(material_data)
            
            self.status_bar.showMessage(f"Загружен: {os.path.basename(file_path)}")
            
        except Exception as e:
            print(f"Ошибка загрузки файла: {e}")
            QMessageBox.critical(self, "Ошибка", f"Ошибка загрузки файла: {str(e)}")
    
    def display_basic_info(self, material_data):
        """Отображение базовой информации о материале"""
        if isinstance(material_data, list) and len(material_data) > 0:
            material_obj = material_data[0]
        else:
            material_obj = material_data
            
        material_name = material_obj.get('Name', 'Unknown')
        material_class = material_obj.get('Class', '')
        
        stats_text = f"""
        <h2>Базовая информация о материале</h2>
        <b>Имя:</b> {material_name}<br>
        <b>Класс:</b> {material_class}<br>
        <p><i>Расширенный парсер недоступен.</i></p>
        """
        
        # Показываем сырые свойства если есть
        properties = material_obj.get('Properties', {})
        if properties:
            stats_text += "<h3>Основные свойства:</h3>"
            for key, value in list(properties.items())[:10]:
                stats_text += f"<b>{key}:</b> {value}<br>"
        
        self.stats_text.setHtml(stats_text)
    
    def display_advanced_info(self):
        """Отображение расширенной информации с использованием парсера"""
        if not self.material_parser:
            print("display_advanced_info: material_parser отсутствует")
            return
        
        print("display_advanced_info: начало")
        
        try:
            summary = self.material_parser.get_material_summary()
            print(f"Материал: {summary['name']}")
            print(f"Параметры: {summary['stats']['total_parameters']}")
            print(f"Текстуры: {summary['stats']['total_textures']}")
            print(f"Функции: {summary['stats']['total_functions']}")
            
            stats_text = f"""
            <h2>Расширенная информация о материале</h2>
            <b>Имя:</b> {summary['name']}<br>
            <b>Класс:</b> {summary['class']}<br>
            <b>Blend Mode:</b> {summary['blend_mode']}<br>
            <b>Shading Model:</b> {summary['shading_model']}<br>
            <b>Two Sided:</b> {summary['two_sided']}<br>
            <h3>Статистика:</h3>
            <b>Параметры:</b> {summary['stats']['total_parameters']}<br>
            <b>Текстуры:</b> {summary['stats']['total_textures']}<br>
            <b>Функции:</b> {summary['stats']['total_functions']}<br>
            """
            
            if 'parameter_categories' in summary['stats']:
                stats_text += "<h3>Категории параметров:</h3>"
                for category, count in summary['stats']['parameter_categories'].items():
                    stats_text += f"<b>{category}:</b> {count}<br>"
            
            if 'usage_flags' in summary and summary['usage_flags']:
                stats_text += "<h3>Флаги использования:</h3>"
                for flag in summary['usage_flags']:
                    stats_text += f"• {flag}<br>"
            
            self.stats_text.setHtml(stats_text)
            
            # ОБНОВЛЯЕМ ВСЕ ВКЛАДКИ
            self.properties_panel.display_material_info(self.material_parser)
            self.graph_view.display_material_graph(self.material_parser)
            self.pins_view.display_pins_connections(self.material_parser)
            self.connections_graph.display_connections_graph(self.material_parser)
            
            print("display_advanced_info: завершено успешно")
            
        except Exception as e:
            print(f"display_advanced_info: ошибка: {e}")
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    viewer = MaterialViewer()
    viewer.show()
    sys.exit(app.exec_())