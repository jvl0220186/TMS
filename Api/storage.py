"""
Sistema de almacenamiento JSON con funciones save_to_json() y load_from_json()
"""
import json
import os
from pathlib import Path
from typing import List, Dict, Optional, Any

class JSONStorage:
    def __init__(self, data_dir: str = "db"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)
        
        # Inicializar archivos JSON si no existen
        self.entities = [
            "usuarios",
            "pedidos", 
            "planeacion",
            "entregas_evidencias",
            "config_logistica"
        ]
        
        # Inicializar archivos
        for entity in self.entities:
            file_path = self.data_dir / f"{entity}.json"
            if not file_path.exists():
                if entity == "config_logistica":
                    # Config es un objeto, no una lista
                    default_data = {
                        "punto_partida_almacen": {"lat": 25.7265, "lng": -100.3120, "nombre": "CEDIS Principal"},
                        "costo_km_promedio": 12.50,
                        "capacidad_maxima_m3": 15.0,
                        "api_keys": {"google_maps": ""}
                    }
                    self.save_to_json(entity, default_data)
                else:
                    # El resto son listas
                    self.save_to_json(entity, [])
    
    def _get_file_path(self, entity: str) -> Path:
        """Obtener ruta del archivo JSON para una entidad"""
        return self.data_dir / f"{entity}.json"
    
    def load_from_json(self, entity: str) -> Any:
        """
        Cargar datos desde un archivo JSON
        
        Args:
            entity: Nombre de la entidad (usuarios, pedidos, etc.)
        
        Returns:
            Lista de objetos o diccionario según el tipo de entidad
        """
        file_path = self._get_file_path(entity)
        try:
            if not file_path.exists():
                return [] if entity != "config_logistica" else {}
            
            with open(file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                return data
        except (FileNotFoundError, json.JSONDecodeError) as e:
            print(f"Error cargando {entity}: {e}")
            return [] if entity != "config_logistica" else {}
    
    def save_to_json(self, entity: str, data: Any):
        """
        Guardar datos en un archivo JSON
        
        Args:
            entity: Nombre de la entidad
            data: Datos a guardar (lista o diccionario)
        """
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
        if entity == "config_logistica":
            return data  # Retorna el objeto completo
        return data if isinstance(data, list) else []
    
    def get_by_id(self, entity: str, id_value: Any, id_field: str = "id") -> Optional[Dict]:
        """
        Obtener un registro por ID
        
        Args:
            entity: Nombre de la entidad
            id_value: Valor del ID a buscar
            id_field: Nombre del campo ID (id, pedido_id, planeacion_id, etc.)
        """
        records = self.get_all(entity)
        if entity == "config_logistica":
            return records  # Es un objeto, no una lista
        
        return next((r for r in records if r.get(id_field) == id_value), None)
    
    def get_next_id(self, entity: str, id_field: str = "id") -> int:
        """
        Obtener el siguiente ID disponible
        
        Args:
            entity: Nombre de la entidad
            id_field: Nombre del campo ID
        """
        if entity == "config_logistica":
            return None  # No aplica para config
        
        records = self.get_all(entity)
        if not records:
            return 1
        
        # Buscar el máximo ID numérico
        ids = [r.get(id_field, 0) for r in records if isinstance(r.get(id_field), int)]
        if not ids:
            return 1
        
        return max(ids) + 1
    
    def create(self, entity: str, data: Dict, id_field: str = "id") -> Dict:
        """
        Crear un nuevo registro
        
        Args:
            entity: Nombre de la entidad
            data: Datos del nuevo registro
            id_field: Nombre del campo ID
        """
        if entity == "config_logistica":
            # Para config, actualizamos el objeto completo
            current = self.load_from_json(entity)
            current.update(data)
            self.save_to_json(entity, current)
            return current
        
        records = self.get_all(entity)
        
        # Verificar si ya existe un registro con el mismo ID
        if id_field in data and data[id_field] is not None:
            existing = next((r for r in records if r.get(id_field) == data[id_field]), None)
            if existing:
                # Si existe, actualizar en lugar de crear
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
        """
        Actualizar un registro
        
        Args:
            entity: Nombre de la entidad
            id_value: Valor del ID a actualizar (ignorado para config_logistica)
            id_field: Nombre del campo ID (ignorado para config_logistica)
        """
        if entity == "config_logistica":
            current = self.load_from_json(entity)
            if isinstance(current, dict):
                current.update(update_data)
                self.save_to_json(entity, current)
                return current
            return None
        
        records = self.get_all(entity)
        for i, record in enumerate(records):
            if record.get(id_field) == id_value:
                records[i] = {**record, **update_data}
                self.save_to_json(entity, records)
                return records[i]
        return None
    
    def delete(self, entity: str, id_value: Any, id_field: str = "id") -> bool:
        """
        Eliminar un registro
        
        Args:
            entity: Nombre de la entidad
            id_value: Valor del ID a eliminar
            id_field: Nombre del campo ID
        """
        if entity == "config_logistica":
            return False  # No se puede eliminar config
        
        records = self.get_all(entity)
        original_count = len(records)
        records = [r for r in records if r.get(id_field) != id_value]
        
        if len(records) < original_count:
            self.save_to_json(entity, records)
            return True
        return False
