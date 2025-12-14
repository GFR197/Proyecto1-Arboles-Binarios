
# cli.py
from filesystem_tree import FileSystemTree
import os # Importación de 'os'

class CLI:
    """
    Interfaz de línea de comandos para interactuar con el FileSystemTree.
    Comandos tipo mkdir, touch, mv, rm, search, export preorden.
    """
    def __init__(self, tree: FileSystemTree):
        self.tree = tree
        self.current_node = tree.root # Mantiene el seguimiento de la ubicación actual
        
    def get_prompt(self):
        """Genera el indicador de línea de comandos."""
        return f"FS:{self.tree.get_full_path(self.current_node)}$ "

    def run(self):
        """Bucle principal de la CLI."""
        print("--- File System Tree CLI ---")
        print("Escribe 'help' para ver la lista de comandos.")
        self.tree.load() # Cargar el estado al inicio
        
        while True:
            try:
                command_line = input(self.get_prompt()).strip()
                if not command_line:
                    continue
                
                parts = command_line.split()
                command = parts[0].lower()
                args = parts[1:]
                
                # Ejecutar comando
                if command == 'exit':
                    break
                elif command == 'help':
                    self._show_help()
                elif command == 'mkdir':
                    self._handle_mkdir(args)
                elif command == 'touch':
                    self._handle_touch(args)
                elif command == 'ls':
                    self._handle_ls(args)
                elif command == 'pwd':
                    self._handle_pwd()
                elif command == 'cd':
                    self._handle_cd(args)
                elif command == 'mv':
                    self._handle_mv(args)
                elif command == 'rm':
                    self._handle_rm(args)
                elif command == 'rename':
                    self._handle_rename(args)
                elif command == 'search':
                    self._handle_search(args)
                elif command == 'export':
                    self._handle_export(args)
                elif command == 'save':
                    self.tree.save()
                else:
                    print(f"Comando desconocido: {command}. Escribe 'help'.")
            
            except EOFError: 
                break
            except Exception as e:
                # mostrar la excepción sin detener la CLI
                print(f"Error inesperado: {e}") 

        self.tree.save() # Guardar el estado al salir
        print("Saliendo. Estado del sistema de archivos guardado.")

    # --- Manejadores de Comandos
    
    def _resolve_path(self, path: str) -> str:
        """
        Convierte una ruta relativa o absoluta en una ruta absoluta de estilo UNIX '/'.
        Esto previene los problemas de la barra invertida de Windows.
        """
        # 1. Normalizar usando las herramientas del SO (maneja '..' y '.')
        normalized_path = os.path.normpath(path)
        
        # 2. Forzar el separador de ruta a ser '/' (UNIX-style)
        normalized_path = normalized_path.replace(os.path.sep, '/') 
        
        # 3. La lógica de resolución (absoluta vs. relativa)
        if normalized_path.startswith('/'):
            # Si ya es absoluta, asegurarse de que solo tiene una barra al inicio
            return '/' + normalized_path.lstrip('/')
        
        # Si es relativa, unir con la ruta actual
        current_path = self.tree.get_full_path(self.current_node)
        
        # Usamos os.path.join y reemplazamos los separadores de vuelta a '/'
        resolved_path = os.path.join(current_path, normalized_path)
        return resolved_path.replace(os.path.sep, '/') # <--- CORRECCIÓN 2
        
    def _show_help(self):
        """Muestra la lista de comandos disponibles."""
        print("""
Comandos disponibles:
  help                    - Muestra esta ayuda.
  exit                    - Guarda y sale de la CLI.
  save                    - Guarda el estado actual a JSON.
  
  mkdir <path>            - Crea una nueva carpeta.
  touch <path> [content]  - Crea un nuevo archivo con contenido opcional.
  ls [path]               - Lista los hijos de la carpeta actual o especificada.
  pwd                     - Muestra la ruta completa del directorio actual.
  cd <path>               - Cambia el directorio actual.
  
  mv <source> <dest>      - Mueve/renombra un nodo.
  rm <path>               - Mueve un nodo a la papelera temporal.
  rename <path> <new_name> - Renombra un nodo.
  
  search exact <name>     - Busca coincidencias exactas por nombre.
  search prefix <prefix>  - Búsqueda por prefijo con autocompletado (Trie).
  
  export preorder         - Exporta el recorrido en preorden.
        """)
        
    def _handle_mkdir(self, args):
        if len(args) != 1:
            print("Uso: mkdir <path>")
            return
        path = self._resolve_path(args[0])
        self.tree.create_node(path, 'carpeta')

    def _handle_touch(self, args):
        if not args:
            print("Uso: touch <path> [content]")
            return
        path = self._resolve_path(args[0])
        content = " ".join(args[1:]) if len(args) > 1 else None
        self.tree.create_node(path, 'archivo', content)
        
    def _handle_ls(self, args):
        path = self._resolve_path(args[0]) if args else self.tree.get_full_path(self.current_node)
        self.tree.list_children(path)

    def _handle_pwd(self):
        print(self.tree.get_full_path(self.current_node))
        
    def _handle_cd(self, args):
        if len(args) != 1:
            print("Uso: cd <path>")
            return
            
        path = self._resolve_path(args[0])
        target_node = self.tree._get_node_by_path(path) 
        
        if target_node and target_node.tipo == 'carpeta':
            self.current_node = target_node
        elif target_node:
            print(f"Error: '{path}' es un archivo, no una carpeta.")
        else:
            print(f"Error: Carpeta '{path}' no encontrada.")

    def _handle_mv(self, args):
        if len(args) != 2:
            print("Uso: mv <source> <dest>")
            return
        source_path = self._resolve_path(args[0])
        dest_path = self._resolve_path(args[1])
        self.tree.move_node(source_path, dest_path)

    def _handle_rm(self, args):
        if len(args) != 1:
            print("Uso: rm <path>")
            return
        path = self._resolve_path(args[0])
        self.tree.delete_node(path)
        
    def _handle_rename(self, args):
        if len(args) != 2:
            print("Uso: rename <path> <new_name>")
            return
        path = self._resolve_path(args[0])
        new_name = args[1]
        self.tree.rename_node(path, new_name)

    def _handle_search(self, args):
        if len(args) < 2 or (args[0] not in ['exact', 'prefix']):
            print("Uso: search exact <name> | search prefix <prefix>")
            return
            
        search_type = args[0].lower()
        query = " ".join(args[1:])
        
        if search_type == 'exact':
            results = self.tree.search_exact(query)
            if results:
                print(f"\nResultados de búsqueda exacta para '{query}':")
                for path in results:
                    print(f"  - {path}")
            else:
                print(f"No se encontraron nodos con el nombre exacto '{query}'.")

        elif search_type == 'prefix':
            results = self.tree.search_autocomplete(query)
            if results:
                print(f"\nResultados de autocompletado para prefijo '{query}':")
                for name, paths in results:
                    print(f"  - Nombre: {name}")
                    for path in paths:
                        print(f"    -> {path}")
            else:
                print(f"No se encontraron nombres que comiencen con '{query}'.")

    def _handle_export(self, args):
        if len(args) != 1 or args[0].lower() != 'preorder':
            print("Uso: export preorder")
            return
        self.tree.export_preorder()