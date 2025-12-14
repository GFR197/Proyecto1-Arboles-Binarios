# filesystem_tree.py
import json
import os
from typing import Optional, Dict

# Importar clases de las estructuras auxiliares
from node import Node 
from trie import Trie

class FileSystemTree:
    """
    Implementa el árbol general para la jerarquía de archivos/carpetas.
    Gestiona operaciones, persistencia y estructuras auxiliares.
    """
    def __init__(self, json_file="fs_tree_data.json"):
        self.root = Node(name="/", node_type="carpeta")
        self.json_file = json_file
        # Mapa hash para búsqueda exacta por ID (necesario para mv, rm, etc.)
        self.id_map: Dict[str, Node] = {self.root.id: self.root}
        # Mapa hash para búsqueda exacta por nombre (opcional, mejora search)
        self.name_map: Dict[str, list] = {"/": [self.root.id]}
        # Trie para autocompletado de nombres 
        self.name_trie = Trie()
        self.name_trie.insert("/", self.root.id)

        # Papelera temporal (Implementación simple: Mapa de ID -> Nodo) 
        self.trash: Dict[str, Node] = {} 

    #  Persistencia (Guardar/Cargar JSON)  
    
    def save(self):
        """Guarda el estado del árbol en un archivo JSON local."""
        with open(self.json_file, 'w') as f:
            json.dump(self.root.to_dict(), f, indent=4)
        print(f"Estado guardado en {self.json_file}")

    def load(self):
        """Carga el estado del árbol desde un archivo JSON local."""
        if not os.path.exists(self.json_file):
            print("Archivo de persistencia no encontrado. Creando árbol vacío.")
            return

        try:
            with open(self.json_file, 'r') as f:
                data = json.load(f)
            
            self.root = Node.from_dict(data)
            # Reconstruir mapas y Trie al cargar (crucial)
            self._rebuild_indices(self.root)
            print(f"Estado cargado desde {self.json_file}")

        except Exception as e:
            print(f"Error al cargar el archivo JSON: {e}")
            print("Iniciando con un árbol vacío.")
    
    def _rebuild_indices(self, node: Node):
        """Función recursiva para reconstruir id_map, name_map y name_trie."""
        self.id_map[node.id] = node
        
        # Reconstruir name_map
        if node.nombre not in self.name_map:
            self.name_map[node.nombre] = []
        if node.id not in self.name_map[node.nombre]:
             self.name_map[node.nombre].append(node.id)

        # Reconstruir Trie
        self.name_trie.insert(node.nombre, node.id)

        for child in node.children:
            self._rebuild_indices(child)


    #  Utilidades Internas -

    def _get_node_by_path(self, path: str) -> Optional[Node]:
        """Busca un nodo a partir de su ruta absoluta."""
        if path == "/":
            return self.root
        
        path_parts = path.strip("/").split("/")
        current_node = self.root
        
        for part in path_parts:
            found = False
            for child in current_node.children:
                if child.nombre == part:
                    current_node = child
                    found = True
                    break
            if not found:
                return None
                
        return current_node

    def _get_parent_and_name_from_path(self, path: str) -> tuple[Optional[Node], str]:
        """Obtiene el nodo padre y el nombre del nuevo nodo/destino a partir de una ruta."""
        if path == "/":
             return None, "/" # Caso especial para la raíz

        parent_path = os.path.dirname(path)
        if not parent_path: # Si la ruta es solo un nombre  el padre es la raíz
            parent_path = "/"
        
        parent = self._get_node_by_path(parent_path)
        name = os.path.basename(path)
        
        return parent, name

    #  Operaciones Obligatorias  

    def create_node(self, path: str, node_type: str, content: Optional[str] = None) -> bool:
        """Crea un nodo (carpeta/archivo) en la ruta especificada (tipo mkdir/touch)."""
        parent, name = self._get_parent_and_name_from_path(path)

        if parent is None:
            print(f"Error: La ruta padre de '{path}' no existe o es inválida.")
            return False
        
        if parent.tipo != 'carpeta':
            print(f"Error: El nodo padre '{parent.nombre}' no es una carpeta.")
            return False

        # Verificar si ya existe un hijo con el mismo nombre
        if any(child.nombre == name for child in parent.children):
            print(f"Error: Ya existe un nodo con el nombre '{name}' en '{self.get_full_path(parent)}'.")
            return False

        new_node = Node(name, node_type, content if node_type == 'archivo' else None)
        new_node.parent = parent
        parent.children.append(new_node)
        
        # Actualizar índices
        self.id_map[new_node.id] = new_node
        self.name_trie.insert(new_node.nombre, new_node.id)
        if new_node.nombre not in self.name_map:
            self.name_map[new_node.nombre] = []
        self.name_map[new_node.nombre].append(new_node.id)

        print(f"{node_type.capitalize()} '{name}' creado en '{self.get_full_path(parent)}'.")
        return True

    def move_node(self, source_path: str, dest_path: str) -> bool:
        """Mueve un nodo de una ruta a otra (tipo mv)."""
        source_node = self._get_node_by_path(source_path)
        if not source_node or source_node is self.root:
            print(f"Error: Nodo de origen '{source_path}' no encontrado o es la raíz.")
            return False

        # 1. Obtener el padre de destino y el nuevo nombre
        dest_parent, new_name = self._get_parent_and_name_from_path(dest_path)
        
        if dest_parent is None:
            print(f"Error: La ruta de destino padre no existe.")
            return False
            
        if dest_parent.tipo != 'carpeta':
            print(f"Error: El nodo de destino '{dest_parent.nombre}' no es una carpeta.")
            return False
            
        # 2. Verificar si el nodo de origen es un ancestro del destino (movimiento no permitido)
        temp = dest_parent
        while temp:
            if temp.id == source_node.id:
                print("Error: No se puede mover una carpeta dentro de sí misma o un descendiente.")
                return False
            temp = temp.parent
        
        # 3. Verificar colisión de nombre en el destino
        if any(child.nombre == new_name for child in dest_parent.children):
            print(f"Error: Ya existe un nodo llamado '{new_name}' en el destino.")
            return False
            
        # 4. Quitar del padre original (source_node.parent siempre existe si no es la raíz)
        old_parent = source_node.parent
        old_parent.children.remove(source_node)
        
        # 5. Si el nombre ha cambiado, actualizar índices (Trie y name_map)
        if source_node.nombre != new_name:
            # Eliminar del Trie y name_map con el nombre antiguo
            self.name_trie.remove(source_node.nombre, source_node.id)
            self.name_map[source_node.nombre].remove(source_node.id)
            if not self.name_map[source_node.nombre]:
                del self.name_map[source_node.nombre]

            # Actualizar el nombre del nodo y reinsertar en los índices
            source_node.nombre = new_name
            self.name_trie.insert(new_name, source_node.id)
            if new_name not in self.name_map:
                self.name_map[new_name] = []
            self.name_map[new_name].append(source_node.id)

        # 6. Añadir al nuevo padre y actualizar la referencia de parent
        source_node.parent = dest_parent
        dest_parent.children.append(source_node)

        print(f"Nodo movido de '{source_path}' a '{dest_path}'.")
        return True
        
    def rename_node(self, path: str, new_name: str) -> bool:
        """Renombra un nodo."""
        node = self._get_node_by_path(path)
        if not node or node is self.root:
            print(f"Error: Nodo '{path}' no encontrado o es la raíz.")
            return False
            
        parent = node.parent
        # Verificar colisión de nombre
        if any(child.nombre == new_name for child in parent.children if child is not node):
            print(f"Error: Ya existe un nodo llamado '{new_name}' en el mismo directorio.")
            return False

        old_name = node.nombre
        if old_name == new_name:
            print("El nombre es el mismo, no se requiere renombrar.")
            return True

        # 1. Actualizar índices: eliminar nombre antiguo
        self.name_trie.remove(old_name, node.id)
        self.name_map[old_name].remove(node.id)
        if not self.name_map[old_name]:
            del self.name_map[old_name]

        # 2. Renombrar el nodo
        node.nombre = new_name
        
        # 3. Actualizar índices: insertar nombre nuevo
        self.name_trie.insert(new_name, node.id)
        if new_name not in self.name_map:
            self.name_map[new_name] = []
        self.name_map[new_name].append(node.id)

        print(f"Nodo renombrado de '{old_name}' a '{new_name}'.")
        return True

    def delete_node(self, path: str) -> bool:
        """Elimina un nodo y lo mueve a la papelera temporal (tipo rm)."""
        node_to_delete = self._get_node_by_path(path)
        if not node_to_delete or node_to_delete is self.root:
            print(f"Error: Nodo '{path}' no encontrado o es la raíz.")
            return False
            
        parent = node_to_delete.parent
        # 1. Quitar del padre original
        parent.children.remove(node_to_delete)
        
        # 2. Mover a la papelera y quitar de todos los índices (recursivamente)
        self.trash[node_to_delete.id] = node_to_delete
        self._remove_node_and_descendants_from_indices(node_to_delete)
        
        print(f"Nodo '{path}' movido a la papelera.")
        return True

    def _remove_node_and_descendants_from_indices(self, node: Node):
        """Función recursiva para limpiar todos los índices (Trie, id_map, name_map)."""
        # Limpiar índices del nodo actual
        if node.id in self.id_map:
            del self.id_map[node.id]
        
        if node.nombre in self.name_map and node.id in self.name_map[node.nombre]:
            self.name_map[node.nombre].remove(node.id)
            if not self.name_map[node.nombre]:
                del self.name_map[node.nombre]

        self.name_trie.remove(node.nombre, node.id)

        # Llamada recursiva para los hijos
        for child in node.children:
            self._remove_node_and_descendants_from_indices(child)
            
    #  Otras Operaciones Obligatorias  
    
    def list_children(self, path: str):
        """Lista los hijos de un nodo."""
        node = self._get_node_by_path(path)
        if not node or node.tipo != 'carpeta':
            print(f"Error: La ruta '{path}' no es una carpeta o no existe.")
            return

        if not node.children:
            print("Carpeta vacía.")
            return
            
        print(f"Contenido de '{self.get_full_path(node)}':")
        for child in node.children:
            type_tag = "[DIR]" if child.tipo == 'carpeta' else "[FILE]"
            print(f"  {type_tag} {child.nombre}")

    def get_full_path(self, node: Node) -> str:
        """Muestra la ruta completa de un nodo."""
        if node is self.root:
            return "/"
        
        parts = []
        current = node
        while current and current is not self.root:
            parts.append(current.nombre)
            current = current.parent
            
        return "/" + "/".join(reversed(parts))

    def export_preorder(self) -> list:
        """Realiza un recorrido en preorden y exporta la lista de rutas."""
        # Recorrido en Preorden: Raíz  Izquierda  Derecha
        def preorder_traversal(node: Node, result: list):
            if node:
                # Exportar la ruta completa del nodo actual
                result.append(self.get_full_path(node)) 
                for child in node.children:
                    preorder_traversal(child, result)

        result = []
        preorder_traversal(self.root, result)
        
        # Exportar a un archivo de texto (requisito de "exportar recorrido") [cite: 1]
        with open("preorder_export.txt", 'w') as f:
            f.write("\n".join(result))
            
        print("Recorrido en Preorden exportado a 'preorder_export.txt'.")
        return result

    # --- Búsqueda ---
    
    def search_autocomplete(self, prefix: str) -> list:
        """Utiliza el Trie para buscar nombres por prefijo (autocompletado)."""
        trie_results = self.name_trie.search_prefix(prefix)
        
        # Formatear resultados para el usuario: (nombre, [lista de rutas])
        formatted_results = []
        for name, ids in trie_results:
            paths = [self.get_full_path(self.id_map[id]) for id in ids]
            formatted_results.append((name, paths))
        
        return formatted_results

    def search_exact(self, name: str) -> list:
        """Búsqueda exacta de nombres con el mapa hash (name_map)."""
        if name in self.name_map:
            ids = self.name_map[name]
            # Convertir IDs a rutas completas
            paths = [self.get_full_path(self.id_map[id]) for id in ids]
            return paths
        return []