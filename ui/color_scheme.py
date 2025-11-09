# ui/color_scheme.py
class ColorScheme:
    """Цветовая схема для различных типов элементов материала"""
    
    # Основные цвета для типов параметров
    PARAMETER_COLORS = {
        'scalar': '#4FC3F7',      # Голубой
        'vector': '#BA68C8',      # Фиолетовый
        'texture': '#4DB6AC',     # Бирюзовый
        'function': '#FFB74D',    # Оранжевый
        'collection': '#AED581',  # Светло-зеленый
    }
    
    # Цвета для пинов материала
    PIN_COLORS = {
        'base_color': '#FF8A65',      # Красновато-оранжевый
        'metallic': '#90A4AE',        # Серо-голубой
        'specular': '#64B5F6',        # Синий
        'roughness': '#81C784',       # Зеленый
        'emissive': '#FFF176',        # Желтый
        'opacity': '#4DB6AC',         # Бирюзовый
        'normal': '#7986CB',          # Индиго
        'world_position_offset': '#F06292',  # Розовый
        'refraction': '#4DD0E1',      # Голубой
    }
    
    # Цвета для категорий параметров
    CATEGORY_COLORS = {
        'Color': '#EF5350',       # Красный
        'PBR': '#5C6BC0',         # Индиго
        'Normal': '#29B6F6',      # Синий
        'Emissive': '#FFA726',    # Оранжевый
        'Opacity': '#66BB6A',     # Зеленый
        'Refraction': '#26C6DA',  # Бирюзовый
        'UV': '#8D6E63',          # Коричневый
        'World Position': '#78909C',  # Серо-голубой
        'Other': '#BDBDBD',       # Серый
    }
    
    @classmethod
    def get_parameter_color(cls, param_type):
        return cls.PARAMETER_COLORS.get(param_type, '#BDBDBD')
    
    @classmethod
    def get_pin_color(cls, pin_name):
        return cls.PIN_COLORS.get(pin_name, '#E0E0E0')
    
    @classmethod
    def get_category_color(cls, category):
        return cls.CATEGORY_COLORS.get(category, '#BDBDBD')
    
    @classmethod
    def get_contrast_text_color(cls, background_color):
        """Возвращает контрастный цвет текста для заданного фона"""
        # Простая реализация - для темных цветов белый текст, для светлых - черный
        if background_color.startswith('#'):
            background_color = background_color[1:]
        
        r = int(background_color[0:2], 16)
        g = int(background_color[2:4], 16)
        b = int(background_color[4:6], 16)
        
        # Вычисляем яркость (формула из WCAG)
        brightness = (r * 299 + g * 587 + b * 114) / 1000
        return '#000000' if brightness > 128 else '#FFFFFF'