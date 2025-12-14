#  Proyecto 1: Implementación de un Sistema de Archivos con Árboles y Tries

Este proyecto consiste en la implementación de una mini-suite de sistema de archivos en consola utilizando Python, que gestiona una jerarquía de directorios y archivos. [cite_start]El objetivo es reforzar los conceptos de **Árboles Generales**, **Recorridos**, **Persistencia JSON** y estructuras auxiliares como **Tries** para la indexación y autocompletado[cite: 5].

##  Objetivos del Proyecto

* [cite_start]Implementar un Árbol General para simular la estructura de carpetas/archivos (Nodos)[cite: 15].
* [cite_start]Implementar operaciones de manipulación de la jerarquía: crear, mover, renombrar y eliminar (con papelera temporal)[cite: 8].
* [cite_start]Integrar un **Trie** (Árbol de Prefijos) para la búsqueda por prefijo y autocompletado de nombres[cite: 4, 11].
* [cite_start]Implementar la persistencia del árbol en un archivo JSON local[cite: 7, 20].
* [cite_start]Exportar el recorrido del árbol en preorden[cite: 9, 10].
* [cite_start]Proveer una Interfaz de Consola interactiva (CLI) con comandos tipo UNIX[cite: 12].

##  Estructura y Requisitos Técnicos

El proyecto está escrito en **Python 3.x**.

### Dependencias

El proyecto utiliza únicamente librerías estándar de Python (`os`, `json`, `uuid`), por lo que no es necesario instalar paquetes adicionales.

### Modelo de Nodo

[cite_start]Cada nodo en el árbol representa un archivo o carpeta y contiene la siguiente información[cite: 7]:

| Atributo | Tipo | Descripción |
| :--- | :--- | :--- |
| `id` | `UUID` | Identificador único del nodo. |
| `nombre` | `str` | Nombre del archivo o carpeta. |
| `tipo` | `str` | Puede ser `'carpeta'` o `'archivo'`. |
| `contenido` | `str` | [cite_start]Solo aplica para archivos (valor)[cite: 7]. |
| `children` | `list[Node]` | [cite_start]Referencias a los nodos hijos (lista)[cite: 7, 15]. |
| `parent` | `Node` | [cite_start]Referencia al nodo padre (referencia a hijos)[cite: 15]. |

### Archivos Principales

| Archivo | Contenido |
| :--- | :--- |
| `main.py` | Punto de entrada del programa. |
| `cli.py` | [cite_start]Clase que maneja la Interfaz de Consola y los comandos (tipo `mkdir`, `touch`, `mv`, `rm`)[cite: 12]. |
| `filesystem_tree.py` | [cite_start]Lógica del Árbol General, operaciones principales, y persistencia[cite: 15]. |
| `node.py` | Definición de la clase `Node`. |
| `trie.py` | [cite_start]Implementación de la estructura de datos **Trie**[cite: 11]. |
| `fs_tree_data.json` | [cite_start]Archivo de persistencia generado automáticamente[cite: 7, 20]. |

##  Guía de Instalación y Ejecución

1.  **Asegurar los archivos:** Confirma que tienes los cinco archivos (`main.py`, `cli.py`, `filesystem_tree.py`, `node.py`, `trie.py`) en una misma carpeta.

2.  **Ejecutar el Programa:** Abre la terminal en la carpeta del proyecto y ejecuta:

    ```bash
    python main.py
    ```

3.  [cite_start]**Persistencia:** La aplicación cargará el árbol desde `fs_tree_data.json` al inicio (si existe) y lo guardará al usar `exit` o `save`[cite: 20].

##  Comandos Disponibles en la CLI

Una vez dentro de la CLI (`FS:/$`), puedes utilizar los siguientes comandos:

| Comando | Tipo de Operación | Descripción |
| :--- | :--- | :--- |
| `help` | Utilidad | Muestra la lista de comandos. |
| `exit` | Persistencia | Guarda el estado actual y sale de la aplicación. |
| `save` | Persistencia | Guarda el estado actual en el JSON sin salir. |
| **`mkdir <path>`** | Árbol | Crea una nueva carpeta en la ruta especificada. |
| **`touch <path> [content]`** | Árbol | Crea un nuevo archivo con contenido opcional. |
| `ls [path]` | Árbol | [cite_start]Lista los nodos hijos del nodo actual o especificado[cite: 8]. |
| `pwd` | Utilidad | [cite_start]Muestra la ruta completa del directorio actual[cite: 8]. |
| `cd <path>` | Navegación | Cambia el directorio actual. |
| **`mv <source> <dest>`** | Árbol | [cite_start]Mueve un nodo de `source` a `dest`[cite: 8]. |
| **`rm <path>`** | Árbol | [cite_start]Elimina un nodo, moviéndolo a la papelera temporal[cite: 8]. |
| **`rename <path> <new_name>`** | Árbol | [cite_start]Renombra un nodo[cite: 8]. |
| **`search prefix <prefix>`** | Búsqueda | [cite_start]Búsqueda con autocompletado usando el **Trie**[cite: 11]. |
| **`search exact <name>`** | Búsqueda | [cite_start]Búsqueda exacta de títulos con el mapa hash[cite: 11]. |
| **`export preorder`** | Recorrido | [cite_start]Genera el recorrido en preorden y lo exporta a `preorder_export.txt`[cite: 9, 10]. |

##  Pruebas de Demostración

[cite_start]El siguiente script prueba la inserción, eliminación, búsqueda, consistencia tras movimientos y la exportación del recorrido[cite: 13, 23, 29].

```bash
# 1. Crear una estructura con datos para búsqueda
mkdir /A_Data
touch /A_Data/reporte_alpha.txt
mkdir /B_Docs
touch /B_Docs/reporte_beta.txt

# 2. Prueba de Búsqueda (Trie)
search prefix rep

# 3. Prueba de Movimiento y Renombrado
mv /A_Data/reporte_alpha.txt /B_Docs/reporte_alpha.txt
ls /B_Docs
rename /B_Docs/reporte_alpha.txt reporte_final.txt

# 4. Prueba de Eliminación (Papelera)
rm /A_Data # Elimina la carpeta A_Data (y lo que quede dentro)

# 5. Exportar Recorrido
export preorder

# 6. Guardar y Salir
exit