# ui/pins_view.py
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QFrame, QScrollArea, QGridLayout, QGroupBox)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QColor
from ui.color_scheme import ColorScheme

class AnimatedPinGroup(QGroupBox):
    def __init__(self, pin_display_name, pin_name, connections):
        super().__init__()
        self.pin_display_name = pin_display_name
        self.pin_name = pin_name
        self.connections = connections
        self.base_color = ColorScheme.get_pin_color(pin_name)
        self.init_ui()
    
    def init_ui(self):
        self.setStyleSheet(f"""
            QGroupBox {{
                background: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,
                    stop: 0 {self.lighten_color(self.base_color, 1.1)},
                    stop: 1 {self.base_color});
                border: 2px solid {self.darken_color(self.base_color, 0.8)};
                border-radius: 8px;
                margin-top: 10px;
                padding-top: 10px;
                font-weight: bold;
                color: {ColorScheme.get_contrast_text_color(self.base_color)};
            }}
            QGroupBox::title {{
                subcontrol-origin: margin;
                subcontrol-position: top center;
                padding: 2px 10px;
                background-color: {self.darken_color(self.base_color, 0.9)};
                color: {ColorScheme.get_contrast_text_color(self.darken_color(self.base_color, 0.9))};
                border: 1px solid {self.darken_color(self.base_color, 0.8)};
                border-radius: 4px;
            }}
            QGroupBox:hover {{
                background: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,
                    stop: 0 {self.lighten_color(self.base_color, 1.2)},
                    stop: 1 {self.lighten_color(self.base_color, 1.1)});
            }}
        """)
        
        layout = QVBoxLayout()
        self.setLayout(layout)
        
        # Статистика подключений
        stats_layout = QHBoxLayout()
        
        count_label = QLabel(f"🔗 {len(self.connections)} подключ.")
        count_label.setStyleSheet("font-weight: bold;")
        
        types = set(conn[0] for conn in self.connections)
        types_label = QLabel(" • ".join(types))
        types_label.setStyleSheet("font-style: italic; color: #666666;")
        
        stats_layout.addWidget(count_label)
        stats_layout.addStretch()
        stats_layout.addWidget(types_label)
        
        layout.addLayout(stats_layout)
    
    def lighten_color(self, color, factor):
        if color.startswith('#'):
            color = color[1:]
        
        r = min(255, int(int(color[0:2], 16) * factor))
        g = min(255, int(int(color[2:4], 16) * factor))
        b = min(255, int(int(color[4:6], 16) * factor))
        
        return f'#{r:02x}{g:02x}{b:02x}'
    
    def darken_color(self, color, factor):
        return self.lighten_color(color, 1/factor)


class MaterialPinsView(QWidget):
    def __init__(self):
        super().__init__()
        self.init_ui()
        
    def init_ui(self):
        layout = QVBoxLayout()
        self.setLayout(layout)
        
        # Заголовок
        title = QLabel("Подключения к пинам материала")
        title.setFont(QFont("Arial", 14, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        
        # Область прокрутки
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        layout.addWidget(self.scroll_area)
        
        # Контейнер для пинов
        self.pins_container = QWidget()
        self.pins_layout = QVBoxLayout(self.pins_container)
        self.scroll_area.setWidget(self.pins_container)
    
    def display_pins_connections(self, material_parser):
        """Отображение подключений к пинам материала"""
        print("PinsView: начало отображения")
        
        # Очищаем предыдущие данные
        for i in reversed(range(self.pins_layout.count())): 
            widget = self.pins_layout.itemAt(i).widget()
            if widget:
                widget.setParent(None)
        
        if not material_parser:
            no_data_label = QLabel("Нет данных о материале")
            no_data_label.setAlignment(Qt.AlignCenter)
            self.pins_layout.addWidget(no_data_label)
            return
        
        # Создаем группы для основных пинов материала
        pins = [
            ('Base Color', 'base_color'),
            ('Metallic', 'metallic'),
            ('Roughness', 'roughness'),
            ('Normal', 'normal'),
            ('Emissive', 'emissive'),
            ('Opacity', 'opacity'),
            ('World Position Offset', 'world_position_offset'),
            ('Refraction', 'refraction')
        ]
        
        for pin_display_name, pin_name in pins:
            # Создаем группу для каждого пина
            connected_items = self.find_connected_items(pin_name, material_parser)
            pin_group = self.create_pin_group(pin_display_name, pin_name, connected_items)
            self.pins_layout.addWidget(pin_group)
        
        # Добавляем растягивающий элемент
        self.pins_layout.addStretch()
        print("PinsView: отображение завершено")
    
    def create_pin_group(self, pin_display_name, pin_name, connected_items):
        """Создание анимированной группы для пина"""
        group = AnimatedPinGroup(pin_display_name, pin_name, connected_items)
        layout = group.layout()
        
        # Отображаем подключенные элементы
        if connected_items:
            for item_type, item_name, item_data in connected_items:
                item_frame = self.create_animated_item_frame(item_type, item_name, item_data)
                layout.addWidget(item_frame)
        else:
            no_conn_label = QLabel("🎯 Нет подключений")
            no_conn_label.setStyleSheet("color: #999999; font-style: italic;")
            no_conn_label.setAlignment(Qt.AlignCenter)
            layout.addWidget(no_conn_label)
        
        return group
    
    def find_connected_items(self, pin_name, material_parser):
        """Находит элементы, которые могут быть подключены к указанному пину"""
        connected_items = []
        
        # Простой анализ на основе имен и категорий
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
        
        # Ищем параметры
        for param_name, param_data in material_parser.parameters.items():
            param_name_lower = param_name.lower()
            if any(keyword in param_name_lower for keyword in keywords):
                connected_items.append(('parameter', param_name, param_data))
        
        # Ищем текстуры
        for tex_name, tex_data in material_parser.textures.items():
            tex_name_lower = tex_name.lower()
            if any(keyword in tex_name_lower for keyword in keywords):
                connected_items.append(('texture', tex_name, tex_data))
        
        # Ищем функции
        for func_name, func_data in material_parser.functions.items():
            func_name_lower = func_name.lower()
            if any(keyword in func_name_lower for keyword in keywords):
                connected_items.append(('function', func_name, func_data))
        
        return connected_items
    
    def create_animated_item_frame(self, item_type, item_name, item_data):
        """Создает анимированный фрейм для элемента"""
        frame = QFrame()
        frame.setFrameStyle(QFrame.Box)
        
        base_color = ColorScheme.get_parameter_color(item_type)
        
        frame.setStyleSheet(f"""
            QFrame {{
                background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0,
                    stop: 0 {base_color},
                    stop: 1 {self.lighten_color(base_color, 1.1)});
                border: 1px solid {self.darken_color(base_color, 0.8)};
                border-radius: 4px;
                padding: 6px;
                margin: 2px;
            }}
            QFrame:hover {{
                background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0,
                    stop: 0 {self.lighten_color(base_color, 1.1)},
                    stop: 1 {self.lighten_color(base_color, 1.2)});
            }}
        """)
        
        layout = QVBoxLayout()
        frame.setLayout(layout)
        
        # Эмодзи для типов
        type_emojis = {
            'parameter': '📊',
            'texture': '🖼️',
            'function': '⚙️'
        }
        
        emoji = type_emojis.get(item_type, '❓')
        
        header_layout = QHBoxLayout()
        type_label = QLabel(f"{emoji} {item_type.upper()}")
        type_label.setStyleSheet("font-weight: bold;")
        
        header_layout.addWidget(type_label)
        header_layout.addStretch()
        
        layout.addLayout(header_layout)
        
        name_label = QLabel(f"<b>{item_name}</b>")
        layout.addWidget(name_label)
        
        # Дополнительная информация
        if item_type == 'parameter':
            value = str(item_data.get('value', ''))
            if len(value) > 25:
                value = value[:25] + '...'
            layout.addWidget(QLabel(f"📏 {value}"))
        
        return frame
    
    def lighten_color(self, color, factor):
        if color.startswith('#'):
            color = color[1:]
        
        r = min(255, int(int(color[0:2], 16) * factor))
        g = min(255, int(int(color[2:4], 16) * factor))
        b = min(255, int(int(color[4:6], 16) * factor))
        
        return f'#{r:02x}{g:02x}{b:02x}'
    
    def darken_color(self, color, factor):
        return self.lighten_color(color, 1/factor)