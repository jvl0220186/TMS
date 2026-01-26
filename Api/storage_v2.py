"""
Sistema de almacenamiento JSON para la nueva estructura
"""
import json
import os
from pathlib import Path
from typing import List, Dict, Optional, Any
from datetime import datetime

class JSONStorageV2:
    def __init__(self, data_dir: str = "data"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)
        
        # Entidades del sistema
        self.entities = [
            "users",
            "sessions",
            "vehicles",
            "customers",
            "orders",
            "order_items",
            "load_orders",
            "route_stops",
            "checkpoints",
            "delivery_evidence"
        ]
        
        # Inicializar archivos JSON si no existen
        for entity in self.entities:
            file_path = self.data_dir / f"{entity}.json"
            if not file_path.exists():
                self.save_to_json(entity, [])
    
    def _get_file_path(self, entity: str) -> Path:
        """Obtener ruta del archivo JSON para una entidad"""
        return self.data_dir / f"{entity}.json"
    
    def load_from_json(self, entity: str) -> Any:
        """Cargar datos desde un archivo JSON"""
        file_path = self._get_file_path(entity)
        try:
            if not file_path.exists():
                return []
            
            with open(file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                return data
        except (FileNotFoundError, json.JSONDecodeError) as e:
            print(f"Error cargando {entity}: {e}")
            return []
    
    def save_to_json(self, entity: str, data: Any):
        """Guardar datos en un archivo JSON"""
        file_path = self._get_file_path(entity)
        try:
            with open(file_path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"Error guardando {entity}: {e}")
            raise
    
    def get_all(self, entity: str) -> List[Dict]:
        """Obtener todos los registros de una entidad"""
        data = self.load_from_json(entity)
        return data if isinstance(data, list) else []
    
    def get_by_id(self, entity: str, id_value: Any, id_field: str = "id") -> Optional[Dict]:
        """Obtener un registro por ID"""
        records = self.get_all(entity)
        return next((r for r in records if r.get(id_field) == id_value), None)
    
    def get_next_id(self, entity: str, id_field: str = "id") -> int:
        """Obtener el siguiente ID disponible"""
        records = self.get_all(entity)
        if not records:
            return 1
        
        ids = [r.get(id_field, 0) for r in records if isinstance(r.get(id_field), int)]
        if not ids:
            return 1
        
        return max(ids) + 1
    
    def create(self, entity: str, data: Dict, id_field: str = "id") -> Dict:
        """Crear un nuevo registro"""
        records = self.get_all(entity)
        
        # Verificar si ya existe
        if id_field in data and data[id_field] is not None:
            existing = next((r for r in records if r.get(id_field) == data[id_field]), None)
            if existing:
                # Actualizar en lugar de crear
                for i, record in enumerate(records):
                    if record.get(id_field) == data[id_field]:
                        records[i] = {**record, **data}
                        self.save_to_json(entity, records)
                        return records[i]
        
        # Asignar ID si no existe
        if id_field not in data or data[id_field] is None:
            if id_field == "id":
                data[id_field] = self.get_next_id(entity, id_field)
        
        records.append(data)
        self.save_to_json(entity, records)
        return data
    
    def update(self, entity: str, id_value: Any, update_data: Dict, id_field: str = "id") -> Optional[Dict]:
        """Actualizar un registro"""
        records = self.get_all(entity)
        for i, record in enumerate(records):
            if record.get(id_field) == id_value:
                records[i] = {**record, **update_data}
                self.save_to_json(entity, records)
                return records[i]
        return None
    
    def delete(self, entity: str, id_value: Any, id_field: str = "id") -> bool:
        """Eliminar un registro"""
        records = self.get_all(entity)
        original_count = len(records)
        records = [r for r in records if r.get(id_field) != id_value]
        
        if len(records) < original_count:
            self.save_to_json(entity, records)
            return True
        return False
    
    def filter_by(self, entity: str, field: str, value: Any) -> List[Dict]:
        """Filtrar registros por campo"""
        records = self.get_all(entity)
        return [r for r in records if r.get(field) == value]
