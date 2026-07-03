"""
Guarda y carga products desde el disco.
"""
import json
import sqlite3
import os
from . import config
from datetime import datetime

ARCHIVO_JSON = config.ARCHIVO_JSON
ARCHIVO_ERRORES = config.ARCHIVO_ERRORES
ARCHIVO_DB = config.ARCHIVO_DB
ARCHIVO_RESPALDO = config.ARCHIVO_RESPALDO

#-------------------  LOG DE ERRORES EN TXT (.log)  ------------------
def registrar_error(mensaje:str) -> None:
    """
    Crea un registro de errores en archivo .log
    """
    ahora = datetime.now().strftime("%Y-%m-%d %H:%M:%S") # 2026-06-17
    linea = f"[{ahora}] {mensaje}\n"

    try:
        with open(ARCHIVO_ERRORES,"a",encoding="utf-8") as archivo:
            archivo.write(linea)
    except Exception as e:
        print(f"No se pudo escribir en el log: {linea.strip()}")
        print(f"El error es {e}")

# -------- SQL -------------
def obtener_conexion() -> sqlite3.Connection:
    conexion = sqlite3.connect(ARCHIVO_DB)
    conexion.row_factory = sqlite3.Row
    return conexion

def crear_tabla():
    sql = """
        CREATE TABLE IF NOT EXISTS productos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL,
        categoria TEXT NOT NULL,
        precio REAL NOT NULL,
        fecha_creacion TEXT NOT NULL
        )
    """
    try:
        with obtener_conexion() as con:
            con.execute(sql)
        return True
    except Exception as e:
        msg = f"[SQL] error al crear la tabla: {e}"
        print(f"{msg} - se usara JSON para reemplazo")
        registrar_error(msg)
        return False

def sql_obtener_todos() -> list:
    sql = "SELECT id, nombre, categoria, precio, fecha_creacion FROM productos ORDER BY id"
    with obtener_conexion() as con:
        return [dict(fila) for fila in con.execute(sql).fetchall()]

def sql_insertar(nombre: str, categoria: str, precio: float, fecha_creacion: str) -> dict:
    sql = "INSERT INTO productos (nombre, categoria, precio, fecha_creacion) VALUES (?, ?, ?, ?)"
    with obtener_conexion() as con:
        cursor = con.execute(sql, (nombre, categoria, precio, fecha_creacion))
    return {"id": cursor.lastrowid, "nombre": nombre, "categoria": categoria, "precio": precio, "fecha_creacion": fecha_creacion}


def sql_insertar_con_id(id_producto: int, nombre: str, categoria: str, precio: float, fecha_creacion: str) -> dict:
    sql = "INSERT INTO productos (id, nombre, categoria, precio, fecha_creacion) VALUES (?, ?, ?, ?, ?)"
    with obtener_conexion() as con:
        cursor = con.execute(sql, (id_producto, nombre, categoria, precio, fecha_creacion))
    return {"id": id_producto, "nombre": nombre, "categoria": categoria, "precio": precio, "fecha_creacion": fecha_creacion}

def sql_actualizar(nombre: str, categoria: str, precio: float, id_a_actualizar: int) -> bool:
    sql = "UPDATE productos SET nombre = ?, categoria = ?, precio = ? WHERE id = ?"
    with obtener_conexion() as con:
        cursor = con.execute(sql, (nombre, categoria, precio, id_a_actualizar))
        return cursor.rowcount > 0

def sql_eliminar(id_a_eliminar: int) -> bool:
    sql = "DELETE FROM productos WHERE id = ?"
    with obtener_conexion() as con:
        cursor = con.execute(sql, (id_a_eliminar,))
        return cursor.rowcount > 0

# --------- PERSISTENCIA PRINCIPAL --- -----

def insertar_producto(producto: dict) -> dict | None:
    """
    Inserta un nuevo producto en SQLite. Si SQLite falla, usa JSON como respaldo.
    """
    try:
        nuevos_producto = sql_insertar(producto["nombre"], producto["categoria"], producto["precio"], producto["fecha_creacion"])
        return nuevos_producto
    except Exception as e:
        registrar_error(f"insertar_producto SQLite falló: {e}")
        productos = cargar_json()
        producto["id"] = proximo_id(productos)
        productos.append(producto)
        if guardar_json(productos):
            return producto
        return None

def actualizar_producto(productos: list, producto: dict) -> bool:
    """
    Actualiza un producto en SQLite o en JSON si SQLite falla.
    """
    try:
        actualizado = sql_actualizar(producto["nombre"], producto["categoria"], producto["precio"], producto["id"])
        if actualizado:
            return True
    except Exception as e:
        registrar_error(f"actualizar_producto SQLite falló: {e}")

    return guardar_json(productos)

def eliminar_por_id(productos: list, id_a_eliminar: int) -> bool:
    """
    Elimina un producto por ID, usando SQLite o JSON de respaldo.
    """
    try:
        eliminado = sql_eliminar(id_a_eliminar)
        if eliminado:
            return True
    except Exception as e:
        registrar_error(f"eliminar_por_id SQLite falló: {e}")

    for i, producto in enumerate(productos):
        if producto["id"] == id_a_eliminar:
            productos.pop(i)
            return guardar_json(productos)
    return False

# --------- JSON --- -----

def guardar_json(productos: list) -> bool:
    """
    Sobrescribe el archivo JSON con la lista de productos.
    El archivo queda asi:
    [{},{},{}]
    """
    try:
        with open(ARCHIVO_JSON,"w",encoding="utf-8") as archivo:
            json.dump(productos, archivo, indent=4 , ensure_ascii=False)
        return True
    except PermissionError:
        msg = f"Sin permisos para escribir '{ARCHIVO_JSON}'"
        print(f"❌ {msg}")
        registrar_error(msg)
        return False
    except Exception as e:
        msg = f"Eror al guardar JSON: {e}"
        print(f"❌ {msg}")
        registrar_error(msg)
        return False


def crear_respaldo(productos: list) -> bool:
    """Guarda una copia de seguridad de los productos en la carpeta de respaldo."""
    try:
        os.makedirs(os.path.dirname(ARCHIVO_RESPALDO), exist_ok=True)
        with open(ARCHIVO_RESPALDO, "w", encoding="utf-8") as archivo:
            json.dump(productos, archivo, indent=4, ensure_ascii=False)
        return True
    except Exception as e:
        registrar_error(f"crear_respaldo falló: {e}")
        return False

def cargar_json() -> list:
    """
    Lee el archivo json y devuelve la lista de productos
    """

    if not os.path.exists(ARCHIVO_JSON):
        return []

    try:
        with open(ARCHIVO_JSON,"r",encoding="utf-8") as archivo:
            datos = json.load(archivo)
        return datos
    except json.JSONDecodeError as e:
        msg = f"Archivo {ARCHIVO_JSON} corrupto: {e}"
        print(f" ❌ {msg}")
        registrar_error(msg)
        return []
    except Exception as e:
        msg = f"Error al cargar el json: {e}"
        print(f" ❌ {msg}")
        registrar_error(msg)
        return []

def proximo_id(productos: list) -> int:
    """
    Calcula el próximo ID disponible.
    Es el equivalente manual al AUTOINCREMENT de SQL.

    Args:
        productos (list): Lista actual de productos.

    Returns:
        int: El próximo ID a usar.
    """
    if not productos:
        return 1

    # Versión explícita, equivalente a: max(p["id"] for p in productos) + 1
    id_maximo = 0
    for p in productos:
        if p["id"] > id_maximo:
            id_maximo = p["id"]

    return id_maximo + 1

def limpiar_tabla_productos() -> bool:
    """Elimina todos los registros de la tabla de productos."""
    try:
        with obtener_conexion() as con:
            con.execute("DELETE FROM productos")
        return True
    except Exception as e:
        registrar_error(f"limpiar_tabla_productos falló: {e}")
        return False


def cargar_json_a_db(productos: list) -> bool:
    """Inserta los productos cargados desde JSON en la base de datos SQLite."""
    try:
        for producto in productos:
            sql_insertar_con_id(
                producto["id"],
                producto["nombre"],
                producto["categoria"],
                producto["precio"],
                producto["fecha_creacion"],
            )
        return True
    except Exception as e:
        registrar_error(f"cargar_json_a_db falló: {e}")
        return False


def productos_diferentes(productos_db: list, productos_json: list) -> bool:
    if len(productos_db) != len(productos_json):
        return True

    for db, json_prod in zip(productos_db, productos_json):
        if (
            db["id"] != json_prod["id"]
            or db["nombre"] != json_prod["nombre"]
            or db["categoria"] != json_prod["categoria"]
            or float(db["precio"]) != float(json_prod["precio"])
            or db["fecha_creacion"] != json_prod["fecha_creacion"]
        ):
            return True

    return False


def obtener_todos() -> list:
    try:
        productos = sql_obtener_todos()
        productos_json = cargar_json()

        if productos_json and productos_diferentes(productos, productos_json):
            if limpiar_tabla_productos() and cargar_json_a_db(productos_json):
                productos = sql_obtener_todos()

        if not productos and productos_json:
            if cargar_json_a_db(productos_json):
                productos = sql_obtener_todos()

        print("datos cargados correctamente")
        return productos
    except Exception as e:
        registrar_error(f"obtener todo la base de SQLite fallo: {e}")
        print("SQLite no funcionam, usarando json")
        return cargar_json()
