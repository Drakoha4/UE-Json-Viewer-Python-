# ui/connections_graph.py
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QFrame, QScrollArea, QGridLayout, QGroupBox)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QColor

class PinNode(QFrame):
    def __init__(self, pin_name, display_name, color, connection_count):
        super().__init__()
        self.pin_name = pin_name
        self.display_name = display_name
        self.color = color
        self.connection_count = connection_count
        self.init_ui()
    
    def init_ui(self):
        self.setFrameStyle(QFrame.Box)
        self.setFixedSize(150, 80)
        self.setStyleSheet(f"""
            QFrame {{
                background-color: {self.color};
                border: 2px solid #78909c;
                border-radius: 10px;
            }}
        """)
        
        layout = QVBoxLayout()
        self.setLayout(layout)
        
        # Название пина
        name_label = QLabel(self.display_name)
        name_label.setAlignment(Qt.AlignCenter)
        name_label.setStyleSheet("font-weight: bold;")
        layout.addWidget(name_label)
        
        # Количество подключений
        count_label = QLabel(f"{self.connection_count} подключ.")
        count_label.setAlignment(Qt.AlignCenter)
        count_label.setStyleSheet("color: #666; font-size: 10px;")
        layout.addWidget(count_label)

class ConnectionsGraphView(QWidget):
    def __init__(self):
        super().__init__()
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout()
        self.setLayout(layout)
        
        # Заголовок
        title = QLabel("Граф подключений материала")
        title.setFont(QFont("Arial", 14, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        
        # Область прокрутки для графа
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        layout.addWidget(self.scroll_area)
        
        # Контейнер для графа
        self.graph_container = QWidget()
        self.graph_layout = QGridLayout(self.graph_container)
        self.scroll_area.setWidget(self.graph_container)
    
    def display_connections_graph(self, material_parser):
        """Отображение графа подключений"""
        print("ConnectionsGraph: начало отображения")
        
        # Очищаем предыдущие данные
        for i in reversed(range(self.graph_layout.count())): 
            widget = self.graph_layout.itemAt(i).widget()
            if widget:
                widget.setParent(None)
        
        if not material_parser:
            no_data_label = QLabel("Нет данных о материале")
            no_data_label.setAlignment(Qt.AlignCenter)
            self.graph_layout.addWidget(no_data_label, 0, 0)
            return
        
        # Определяем пины и их цвета
        pins = [
            ('base_color', 'Base Color', '#ffcdd2'),
            ('metallic', 'Metallic', '#e1bee7'),
            ('roughness', 'Roughness', '#b2dfdb'),
            ('normal', 'Normal', '#bbdefb'),
            ('emissive', 'Emissive', '#fff9c4'),
            ('opacity', 'Opacity', '#c8e6c9'),
            ('world_position_offset', 'WPO', '#f8bbd0'),
            ('refraction', 'Refraction', '#b2ebf2')
        ]
        
        # Создаем узлы для каждого пина
        row, col = 0, 0
        max_cols = 3
        
        for pin_name, display_name, color in pins:
            # Подсчитываем количество подключений для этого пина
            connection_count = self.count_connections(pin_name, material_parser)
            
            # Создаем узел пина
            pin_node = PinNode(pin_name, display_name, color, connection_count)
            self.graph_layout.addWidget(pin_node, row, col)
            
            col += 1
            if col >= max_cols:
                col = 0
                row += 1
        
        # Устанавливаем минимальный размер контейнера
        row_count = (len(pins) + max_cols - 1) // max_cols
        self.graph_container.setMinimumSize(600, max(400, row_count * 100))
        
        print("ConnectionsGraph: отображение завершено")
    
    def count_connections(self, pin_name, material_parser):
        """Подсчитывает количество подключений к пину"""
        pin_keywords = {
            'base_color': ['color', 'albedo', 'base', 'diffuse'],
            'metallic': ['metal', 'metallic'],
            'roughness': ['rough', 'roughness'],
            'normal': ['normal', 'bump'],
            'emissive': ['emit', 'emissive', 'glow'],
            'opacity': ['opac', 'alpha', 'transparent', 'mask'],
            'world_position_offset': ['world', 'position', 'offset', 'wpo'],
            'refraction': ['refract', 'refr', 'distortion']
        }
        
        keywords = pin_keywords.get(pin_name, [])
        count = 0
        
        # Считаем параметры
        for param_name in material_parser.parameters.keys():
            param_name_lower = param_name.lower()
            if any(keyword in param_name_lower for keyword in keywords):
                count += 1
        
        # Считаем текстуры
        for tex_name in material_parser.textures.keys():
            tex_name_lower = tex_name.lower()
            if any(keyword in tex_name_lower for keyword in keywords):
                count += 1
        
        # Считаем функции
        for func_name in material_parser.functions.keys():
            func_name_lower = func_name.lower()
            if any(keyword in func_name_lower for keyword in keywords):
                count += 1
        
        return count