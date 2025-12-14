# trie.py
class TrieNode:
    """Nodo del Trie."""
    def __init__(self):
        # children: Mapeo de carácter a TrieNode
        self.children = {}
        # is_end_of_word: Indica si este nodo marca el final de un nombre
        self.is_end_of_word = False
        # ids: Lista de IDs de nodos del sistema de archivos con este nombre
        self.ids = [] 

class Trie:
    """Implementación de la estructura Trie para autocompletado."""
    def __init__(self):
        self.root = TrieNode()

    def insert(self, word: str, node_id: str):
        """Inserta un nombre y su ID en el Trie."""
        node = self.root
        for char in word.lower(): # Búsqueda insensible a mayúsculas/minúsculas
            if char not in node.children:
                node.children[char] = TrieNode()
            node = node.children[char]
        
        node.is_end_of_word = True
        if node_id not in node.ids:
            node.ids.append(node_id)

    def search_prefix(self, prefix: str) -> list:
        """Busca todos los nombres que comienzan con el prefijo dado."""
        node = self.root
        for char in prefix.lower():
            if char not in node.children:
                return [] # Prefijo no encontrado
            node = node.children[char]
        
        results = []
        self._collect_all_words(node, prefix, results)
        return results

    def _collect_all_words(self, node: TrieNode, current_prefix: str, results: list):
        """Función auxiliar recursiva para recolectar nombres completos."""
        if node.is_end_of_word:
            # Añadir una tupla (nombre, lista de IDs)
            results.append((current_prefix, node.ids)) 

        for char, child_node in node.children.items():
            self._collect_all_words(child_node, current_prefix + char, results)
            
    # Función de eliminación necesaria para renombrar/eliminar nodos 
    def remove(self, word: str, node_id: str):
        """Elimina un ID específico de la lista de IDs de la palabra."""
        node = self.root
        for char in word.lower():
            if char not in node.children:
                return # La palabra no está en el Trie
            node = node.children[char]
        
        if node.is_end_of_word and node_id in node.ids:
            node.ids.remove(node_id)
            if not node.ids:
                # Opcional: limpiar la palabra si ya no hay IDs asociados. 
                
                pass