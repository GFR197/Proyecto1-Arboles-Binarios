# main.py
from filesystem_tree import FileSystemTree
from cli import CLI

if __name__ == "__main__":
    # Inicializar el árbol
    file_system = FileSystemTree()
    
    # Inicializar y ejecutar la interfaz de consola
    cli = CLI(file_system)
    cli.run()
    