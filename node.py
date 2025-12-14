# node.py
import uuid
from typing import List, Optional

class Node:
    """
    Modelo de un nodo en el sistema de archivos (carpeta o archivo).
    """
    def __init__(self, name: str, node_type: str, content: Optional[str] = None):
        # id: UUID único para identificar el nodo (requisito implícito para persistencia/movimiento)
        self.id = str(uuid.uuid4())
        # nombre: Nombre del archivo/carpeta
        self.nombre = name
        # tipo: 'carpeta' o 'archivo'
        self.tipo = node_type
        # contenido: Valor del archivo (solo aplica si tipo='archivo')
        self.contenido = content
        # children: Lista de nodos hijos (solo aplica si tipo='carpeta')
        self.children: List[Node] = []
        # referencia al padre (útil para calcular ruta y movimientos)
        self.parent: Optional['Node'] = None

    def to_dict(self):
        """Convierte el nodo a un diccionario para la persistencia JSON."""
        return {
            'id': self.id,
            'nombre': self.nombre,
            'tipo': self.tipo,
            'contenido': self.contenido,
            'children': [child.to_dict() for child in self.children]
            # No se serializa 'parent' para evitar ciclos de referencia en JSON
        }

    @staticmethod
    def from_dict(data: dict):
        """Crea un objeto Node a partir de un diccionario (cargar desde JSON)."""
        node = Node(data['nombre'], data['tipo'], data.get('contenido'))
        node.id = data['id'] # Asegura que se mantenga el ID original
        
        # Reconstruir hijos y establecer referencias al padre
        for child_data in data.get('children', []):
            child_node = Node.from_dict(child_data)
            child_node.parent = node
            node.children.append(child_node)
            
        return node