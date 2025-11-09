# ui/graph_view.py
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QFrame, QScrollArea, QGridLayout, QGroupBox,
                             QGraphicsView, QGraphicsScene, QGraphicsWidget,
                             QGraphicsLinearLayout, QGraphicsProxyWidget)
from PyQt5.QtCore import Qt, QPropertyAnimation, QEasingCurve, pyqtProperty, QPointF
from PyQt5.QtGui import QFont, QColor, QPainter, QPen, QBrush, QLinearGradient
from ui.color_scheme import ColorScheme

class AnimatedNodeFrame(QFrame):
    def __init__(self, node_type, node_name, node_data):
        super().__init__()
        self.node_type = node_type
        self.node_name = node_name
        self.node_data = node_data
        self.normal_color = ColorScheme.get_parameter_color(node_type)
        self.hover_color = self.lighten_color(self.normal_color, 1.2)
        self.init_ui()
        self.setup_animation()
    
    def init_ui(self):
        self.setFrameStyle(QFrame.Box)
        self.setStyleSheet(f"""
            QFrame {{
                background-color: {self.normal_color};
                border: 2px solid {self.darken_color(self.normal_color, 0.7)};
                border-radius: 8px;
                padding: 8px;
                margin: 2px;
            }}
        """)
        self.setMinimumWidth(200)
        self.setMaximumWidth(280)
        
        layout = QVBoxLayout()
        self.setLayout(layout)
        
        # Заголовок с иконкой
        title_layout = QHBoxLayout()
        
        # Простая текстовая иконка в зависимости от типа
        icon_text = {
            'scalar': 'S', 'vector': 'V', 'texture': 'T', 
            'function': 'F', 'collection': 'C'
        }.get(self.node_type, '?')
        
        icon_label = QLabel(icon_text)
        icon_label.setStyleSheet("""
            QLabel {
                background-color: rgba(0, 0, 0, 0.2);
                border-radius: 10px;
                padding: 4px 8px;
                font-weight: bold;
                color: white;
            }
        """)
        icon_label.setFixedSize(20, 20)
        icon_label.setAlignment(Qt.AlignCenter)
        
        name_label = QLabel(f"<b>{self.node_name}</b>")
        name_label.setStyleSheet("color: #333333;")
        
        title_layout.addWidget(icon_label)
        title_layout.addWidget(name_label)
        title_layout.addStretch()
        
        layout.addLayout(title_layout)
        
        # Содержимое ноды
        if 'value' in self.node_data:
            value = str(self.node_data['value'])
            if len(value) > 30:
                value = value[:30] + '...'
            value_label = QLabel(f"Value: {value}")
            value_label.setWordWrap(True)
            layout.addWidget(value_label)
        
        if 'type' in self.node_data:
            type_label = QLabel(f"Type: {self.node_data['type']}")
            layout.addWidget(type_label)
        
        if 'category' in self.node_data:
            category_color = ColorScheme.get_category_color(self.node_data['category'])
            category_label = QLabel(f"Category: {self.node_data['category']}")
            category_label.setStyleSheet(f"""
                QLabel {{
                    background-color: {category_color};
                    color: {ColorScheme.get_contrast_text_color(category_color)};
                    border-radius: 3px;
                    padding: 2px 6px;
                }}
            """)
            layout.addWidget(category_label)
    
    def setup_animation(self):
        self.animation = QPropertyAnimation(self, b"color_factor")
        self.animation.setDuration(200)
        self.animation.setEasingCurve(QEasingCurve.OutCubic)
    
    def enterEvent(self, event):
        self.animation.setStartValue(1.0)
        self.animation.setEndValue(1.2)
        self.animation.start()
        super().enterEvent(event)
    
    def leaveEvent(self, event):
        self.animation.setStartValue(1.2)
        self.animation.setEndValue(1.0)
        self.animation.start()
        super().leaveEvent(event)
    
    def get_color_factor(self):
        return getattr(self, '_color_factor', 1.0)
    
    def set_color_factor(self, factor):
        self._color_factor = factor
        current_color = self.lighten_color(self.normal_color, factor)
        self.setStyleSheet(f"""
            QFrame {{
                background-color: {current_color};
                border: 2px solid {self.darken_color(current_color, 0.7)};
                border-radius: 8px;
                padding: 8px;
                margin: 2px;
            }}
        """)
    
    color_factor = pyqtProperty(float, get_color_factor, set_color_factor)
    
    def lighten_color(self, color, factor):
        """Осветляет цвет на указанный коэффициент"""
        if color.startswith('#'):
            color = color[1:]
        
        r = min(255, int(int(color[0:2], 16) * factor))
        g = min(255, int(int(color[2:4], 16) * factor))
        b = min(255, int(int(color[4:6], 16) * factor))
        
        return f'#{r:02x}{g:02x}{b:02x}'
    
    def darken_color(self, color, factor):
        """Затемняет цвет на указанный коэффициент"""
        return self.lighten_color(color, 1/factor)

class MaterialGraphView(QScrollArea):
    def __init__(self):
        super().__init__()
        self.zoom_factor = 1.0
        self.init_ui()
        
    def init_ui(self):
        self.setWidgetResizable(True)
        self.setFrameStyle(QFrame.NoFrame)
        
        self.container = QWidget()
        self.setWidget(self.container)
        self.layout = QVBoxLayout(self.container)
        
        self.title_label = QLabel("Визуализация структуры материала")
        self.title_label.setFont(QFont("Arial", 12, QFont.Bold))
        self.title_label.setAlignment(Qt.AlignCenter)
        self.layout.addWidget(self.title_label)
        
        # Панель управления масштабом
        control_layout = QHBoxLayout()
        
        zoom_out_btn = QLabel("🔍 -")
        zoom_out_btn.setCursor(Qt.PointingHandCursor)
        zoom_out_btn.mousePressEvent = lambda e: self.zoom_out()
        
        zoom_label = QLabel("100%")
        zoom_label.setObjectName("zoom_label")
        
        zoom_in_btn = QLabel("🔍 +")
        zoom_in_btn.setCursor(Qt.PointingHandCursor)
        zoom_in_btn.mousePressEvent = lambda e: self.zoom_in()
        
        control_layout.addStretch()
        control_layout.addWidget(zoom_out_btn)
        control_layout.addWidget(zoom_label)
        control_layout.addWidget(zoom_in_btn)
        control_layout.addStretch()
        
        self.layout.addLayout(control_layout)
        self.zoom_label = zoom_label
        
    def display_material_graph(self, material_parser):
        # Очищаем предыдущее содержимое
        for i in reversed(range(self.layout.count())): 
            widget = self.layout.itemAt(i).widget()
            if widget and widget not in [self.title_label, self.zoom_label]:
                widget.setParent(None)
        
        if not material_parser:
            no_data_label = QLabel("Нет данных о материале")
            no_data_label.setAlignment(Qt.AlignCenter)
            self.layout.addWidget(no_data_label)
            return
        
        # Создаем анимированные ноды для каждого типа данных
        self.create_animated_section("Параметры", material_parser.parameters, 'scalar')
        self.create_animated_section("Текстуры", material_parser.textures, 'texture')
        self.create_animated_section("Функции", material_parser.functions, 'function')
        
    def create_animated_section(self, title, data, node_type):
        if not data:
            return
            
        group = QGroupBox(f"{title} ({len(data)})")
        
        layout = QGridLayout()
        group.setLayout(layout)
        
        row, col = 0, 0
        max_cols = 3
        
        for name, item_data in list(data.items())[:15]:  # Ограничиваем количество для производительности
            node_frame = AnimatedNodeFrame(node_type, name, item_data)
            layout.addWidget(node_frame, row, col)
            col += 1
            if col >= max_cols:
                col = 0
                row += 1
        
        self.layout.addWidget(group)
    
    def zoom_in(self):
        self.zoom_factor = min(2.0, self.zoom_factor + 0.1)
        self.apply_zoom()
    
    def zoom_out(self):
        self.zoom_factor = max(0.5, self.zoom_factor - 0.1)
        self.apply_zoom()
    
    def reset_zoom(self):
        self.zoom_factor = 1.0
        self.apply_zoom()
    
    def apply_zoom(self):
        # Применяем масштаб ко всем нодам
        for i in range(self.layout.count()):
            item = self.layout.itemAt(i)
            if item.widget() and hasattr(item.widget(), 'setStyleSheet'):
                # Здесь можно добавить реальное масштабирование
                pass
        
        self.zoom_label.setText(f"{int(self.zoom_factor * 100)}%")