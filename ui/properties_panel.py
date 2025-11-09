# ui/properties_panel.py
from PyQt5.QtWidgets import QTreeWidget, QTreeWidgetItem
from PyQt5.QtCore import Qt

class PropertiesPanel(QTreeWidget):
    def __init__(self):
        super().__init__()
        self.setHeaderLabels(["Свойство", "Значение"])
        self.setColumnCount(2)
        
    def display_material_info(self, material_parser):
        """Отображение информации о материале в дереве"""
        print("PropertiesPanel: начало отображения")  # ОТЛАДКА
        
        self.clear()
        
        if not material_parser or not material_parser.material_data:
            print("PropertiesPanel: нет данных для отображения")  # ОТЛАДКА
            return
            
        try:
            # Основная информация о материале
            main_item = QTreeWidgetItem(self, ["Material", material_parser.material_data.get('Name', 'Unknown')])
            
            # Свойства материала
            props_item = QTreeWidgetItem(main_item, ["Properties", ""])
            properties = material_parser.properties
            for key, value in properties.items():
                QTreeWidgetItem(props_item, [str(key), str(value)])
            
            # Параметры
            if material_parser.parameters:
                params_item = QTreeWidgetItem(main_item, ["Parameters", ""])
                for name, data in material_parser.parameters.items():
                    param_item = QTreeWidgetItem(params_item, [name, str(data.get('value', ''))])
                    QTreeWidgetItem(param_item, ["Type", data.get('type', 'unknown')])
                    QTreeWidgetItem(param_item, ["Category", data.get('category', 'unknown')])
            
            # Текстуры
            if material_parser.textures:
                tex_item = QTreeWidgetItem(main_item, ["Textures", ""])
                for name, data in material_parser.textures.items():
                    tex_subitem = QTreeWidgetItem(tex_item, [name, data.get('type', 'unknown')])
                    QTreeWidgetItem(tex_subitem, ["Path", data.get('path', '')])
                    QTreeWidgetItem(tex_subitem, ["Short Name", data.get('short_name', '')])
            
            # Функции
            if material_parser.functions:
                func_item = QTreeWidgetItem(main_item, ["Functions", ""])
                for name, data in material_parser.functions.items():
                    func_subitem = QTreeWidgetItem(func_item, [name, ""])
                    QTreeWidgetItem(func_subitem, ["Path", data.get('path', '')])
                    QTreeWidgetItem(func_subitem, ["Short Name", data.get('short_name', '')])
            
            # Parameter Collections
            if hasattr(material_parser, 'parameter_collections') and material_parser.parameter_collections:
                coll_item = QTreeWidgetItem(main_item, ["Parameter Collections", ""])
                for name, data in material_parser.parameter_collections.items():
                    coll_subitem = QTreeWidgetItem(coll_item, [name, ""])
                    QTreeWidgetItem(coll_subitem, ["Path", data.get('path', '')])
            
            # Разворачиваем дерево для просмотра
            self.expandAll()
            self.resizeColumnToContents(0)
            self.resizeColumnToContents(1)
            
            print("PropertiesPanel: отображение завершено успешно")  # ОТЛАДКА
            
        except Exception as e:
            print(f"PropertiesPanel: ошибка отображения: {e}")  # ОТЛАДКА