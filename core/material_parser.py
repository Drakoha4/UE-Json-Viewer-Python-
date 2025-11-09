# core/material_parser.py
import json
import re
from typing import Dict, List, Any, Optional

class UEMaterialParser:
    def __init__(self, json_file_path: str = None):
        self.json_file_path = json_file_path
        self.material_data = None
        self.properties = {}
        self.parameters = {}
        self.textures = {}
        self.functions = {}
        self.parameter_collections = {}
        
    def load_from_file(self, file_path: str) -> bool:
        self.json_file_path = file_path
        try:
            print(f"Парсер: загрузка файла {file_path}")
            
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                self.material_data = data[0] if isinstance(data, list) else data
            
            print(f"Парсер: данные загружены, тип: {type(self.material_data)}")
            
            result = self.parse_material_basic()
            print(f"Парсер: результат парсинга: {result}")
            
            return result
        except Exception as e:
            print(f"Парсер: ошибка загрузки файла: {e}")
            return False
    
    def parse_material_basic(self) -> bool:
        if not self.material_data:
            print("Парсер: material_data пуст")
            return False
            
        try:
            print("Парсер: начало парсинга")
            
            # Основные свойства
            self.properties = self.material_data.get('Properties', {})
            print(f"Парсер: найдено свойств: {len(self.properties)}")
            
            # Парсим все компоненты
            self.parse_parameters()
            self.parse_textures()
            self.parse_functions()
            self.parse_parameter_collections()
            
            print(f"Парсер: параметры: {len(self.parameters)}")
            print(f"Парсер: текстуры: {len(self.textures)}")
            print(f"Парсер: функции: {len(self.functions)}")
            
            return True
        except Exception as e:
            print(f"Парсер: ошибка парсинга материала: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def parse_parameters(self):
        cached_data = self.material_data.get('CachedExpressionData', {})
        
        # Скалярные параметры
        scalar_params = self._extract_scalar_parameters(cached_data)
        # Векторные параметры  
        vector_params = self._extract_vector_parameters(cached_data)
        
        self.parameters.update(scalar_params)
        self.parameters.update(vector_params)
    
    def _extract_scalar_parameters(self, cached_data: Dict) -> Dict:
        scalar_params = {}
        
        # Парсинг RuntimeEntries
        runtime_entries = cached_data.get('RuntimeEntries', {})
        parameter_info_set = runtime_entries.get('ParameterInfoSet', [])
        
        scalar_names = [param.get('Name', '') for param in parameter_info_set]
        scalar_values = cached_data.get('ScalarValues', [])
        
        for i, name in enumerate(scalar_names):
            if name and i < len(scalar_values):
                scalar_params[name] = {
                    'type': 'scalar',
                    'value': scalar_values[i],
                    'default_value': scalar_values[i],
                    'category': self._categorize_parameter(name)
                }
        
        return scalar_params
    
    def _extract_vector_parameters(self, cached_data: Dict) -> Dict:
        vector_params = {}
        
        # Ищем RuntimeEntries[1], RuntimeEntries1 и другие варианты
        runtime_entries_1 = None
        for key in ['RuntimeEntries[1]', 'RuntimeEntries1', 'RuntimeEntries_1']:
            if key in cached_data:
                runtime_entries_1 = cached_data[key]
                break
        
        if not runtime_entries_1:
            return vector_params
            
        parameter_info_set = runtime_entries_1.get('ParameterInfoSet', [])
        vector_names = [param.get('Name', '') for param in parameter_info_set]
        vector_values = cached_data.get('VectorValues', [])
        
        for i, name in enumerate(vector_names):
            if name and i < len(vector_values):
                vector_params[name] = {
                    'type': 'vector',
                    'value': vector_values[i],
                    'default_value': vector_values[i],
                    'category': self._categorize_parameter(name)
                }
        
        return vector_params
    
    def _categorize_parameter(self, param_name: str) -> str:
        param_name_lower = param_name.lower()
        
        if any(word in param_name_lower for word in ['color', 'albedo', 'base']):
            return 'Color'
        elif any(word in param_name_lower for word in ['rough', 'metal', 'spec']):
            return 'PBR'
        elif any(word in param_name_lower for word in ['normal', 'bump']):
            return 'Normal'
        elif any(word in param_name_lower for word in ['emit', 'glow']):
            return 'Emissive'
        elif any(word in param_name_lower for word in ['opac', 'alpha', 'transparent']):
            return 'Opacity'
        elif any(word in param_name_lower for word in ['refract', 'refr']):
            return 'Refraction'
        else:
            return 'Other'
    
    def parse_textures(self):
        # Пробуем разные возможные расположения текстур
        textures = []
        
        # 1. В корне материала
        if 'ReferencedTextures' in self.material_data:
            textures.extend(self.material_data['ReferencedTextures'])
        
        # 2. В CachedExpressionData
        cached_data = self.material_data.get('CachedExpressionData', {})
        if 'ReferencedTextures' in cached_data:
            textures.extend(cached_data['ReferencedTextures'])
        
        for tex in textures:
            name = tex.get('ObjectName', 'Unknown_Texture')
            path = tex.get('ObjectPath', '')
            
            self.textures[name] = {
                'path': path,
                'type': self._classify_texture_type(name, path),
                'short_name': self._get_texture_short_name(name)
            }
    
    def _classify_texture_type(self, name: str, path: str) -> str:
        name_lower = name.lower()
        
        if 'normal' in name_lower:
            return 'Normal Map'
        elif 'noise' in name_lower:
            return 'Noise'
        elif 'rendertarget' in name_lower:
            return 'Render Target'
        elif 'cube' in name_lower:
            return 'Cube Map'
        else:
            return 'Unknown'
    
    def parse_functions(self):
        cached_data = self.material_data.get('CachedExpressionData', {})
        functions = cached_data.get('FunctionInfos', [])
        
        for func in functions:
            func_name = func.get('Function', {}).get('ObjectName', 'Unknown_Function')
            path = func.get('Function', {}).get('ObjectPath', '')
            
            self.functions[func_name] = {
                'path': path,
                'short_name': self._get_function_short_name(func_name)
            }
    
    def parse_parameter_collections(self):
        cached_data = self.material_data.get('CachedExpressionData', {})
        collections = cached_data.get('ParameterCollectionInfos', [])
        
        for collection in collections:
            name = collection.get('ParameterCollection', {}).get('ObjectName', 'Unknown_Collection')
            self.parameter_collections[name] = {
                'path': collection.get('ParameterCollection', {}).get('ObjectPath', ''),
                'state_id': collection.get('StateId', '')
            }
    
    def get_material_summary(self) -> Dict[str, Any]:
        usage_flags = []
        properties = self.properties
        
        if properties.get('bUsedWithNiagaraSprites', False):
            usage_flags.append('Niagara Sprites')
        if properties.get('bUsesDistortion', False):
            usage_flags.append('Uses Distortion')
        if properties.get('bOutputTranslucentVelocity', False):
            usage_flags.append('Outputs Velocity')
        if properties.get('TwoSided', False):
            usage_flags.append('Two Sided')
        
        parameter_categories = {}
        for param in self.parameters.values():
            category = param.get('category', 'Other')
            parameter_categories[category] = parameter_categories.get(category, 0) + 1
        
        return {
            'name': self.material_data.get('Name', 'Unknown_Material'),
            'class': self.material_data.get('Class', ''),
            'blend_mode': self.properties.get('BlendMode', ''),
            'shading_model': self.properties.get('ShadingModel', ''),
            'two_sided': self.properties.get('TwoSided', False),
            'usage_flags': usage_flags,
            'stats': {
                'total_parameters': len(self.parameters),
                'total_textures': len(self.textures),
                'total_functions': len(self.functions),
                'parameter_categories': parameter_categories
            }
        }
    
    def _get_texture_short_name(self, name: str) -> str:
        short_name = re.sub(r"^Texture2D'|'$", "", name)
        return short_name.split('/')[-1] if '/' in short_name else short_name
    
    def _get_function_short_name(self, name: str) -> str:
        short_name = re.sub(r"^MaterialFunction'|'$", "", name)
        return short_name.split('/')[-1] if '/' in short_name else short_name

    # ДОБАВЛЯЕМ НЕДОСТАЮЩИЕ МЕТОДЫ С ПРАВИЛЬНЫМИ ОТСТУПАМИ
    def analyze_connections(self):
        """Анализ подключений параметров и текстур к пинам материала (заглушка)"""
        # Временно возвращаем пустые данные
        self.connections = {
            'base_color': [],
            'metallic': [],
            'specular': [],
            'roughness': [],
            'emissive': [],
            'opacity': [],
            'normal': [],
            'world_position_offset': [],
            'refraction': []
        }

    def get_material_pins_info(self):
        """Получение информации о пинах материала (заглушка)"""
        if not hasattr(self, 'connections'):
            self.analyze_connections()
        
        return self.connections