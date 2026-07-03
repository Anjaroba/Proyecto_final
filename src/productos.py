"""
Logica de negocio del sistema
"""
from .utils import validar_str , validar_float
from datetime import datetime

def crear_producto(productos: list, proximo_id: int) -> dict:
    """
    Pide los datos del nuevo producto al usuario y lo agrega a la lista.

    Args:
        productos   (list): Lista en memoria donde se agrega el producto.
        proximo_id  (int):  ID que se asignará al nuevo producto.

    Returns:
        dict: El producto recién creado.
    """
    print("\n  --- Nuevo producto ---")
    nombre    = validar_str("  Nombre    : ", campo="nombre")
    categoria = validar_str("  Categoría : ", campo="categoría")
    precio    = validar_float("  Precio    : $", minimo=0.01)

    producto = {
        "id":        proximo_id,
        "nombre":    nombre,
        "categoria": categoria,
        "precio":    precio,
        "fecha_creacion": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    productos.append(producto)
    return producto

def buscar_por_nombre(productos: list, termino: str) -> list:
    """
    Busca productos cuyo nombre contenga el término (sin distinguir mayúsculas).

    Args:
        productos (list): Lista completa de productos.
        termino   (str):  Texto a buscar.

    Returns:
        list: Lista (puede estar vacía) con los productos que coinciden.
    """
    termino_lower = termino.lower()
    # en una linea 
    # return [p for p in productos if termino_lower in p["nombre"].lower()]
    resultados = []

    for p in productos:
        if termino_lower in p["nombre"].lower():
            resultados.append(p)

    return resultados

def buscar_por_id(productos: list, id_buscado: int) -> dict | None:
    """
    Devuelve el producto con ese ID, o None si no existe.

    Args:
        productos  (list): Lista completa de productos.
        id_buscado (int):  ID a buscar.

    Returns:
        dict | None: El producto encontrado, o None.
    """
    for producto in productos:
        if producto["id"] == id_buscado:
            return producto
    return None

def eliminar_por_id(productos: list, id_a_eliminar: int) -> bool:
    """
    Elimina el producto con el ID indicado de la lista en memoria.

    Args:
        productos       (list): Lista completa de productos.
        id_a_eliminar   (int):  ID del producto a eliminar.

    Returns:
        bool: True si se encontró y eliminó, False si no existía.
    """
    for i, producto in enumerate(productos):
        if producto["id"] == id_a_eliminar:
            productos.pop(i)
            return True
    return False

def buscar_por_categoria(productos: list, categoria: str) -> list:
    """
    Busca productos cuya categoría coincida (sin distinguir mayúsculas).

    Args:
        productos (list): Lista completa de productos.
        categoria (str):  Categoría a buscar.

    Returns:
        list: Lista (puede estar vacía) con los productos que coinciden.
    """
    categoria_lower = categoria.lower()
    resultados = []

    for p in productos:
        if categoria_lower == p["categoria"].lower():
            resultados.append(p)

    return resultados

def existe_nombre(productos: list, nombre: str, id_actual: int = None) -> bool:
    """
    Verifica si existe un producto con ese nombre (excepto el id_actual).

    Args:
        productos (list): Lista completa de productos.
        nombre    (str):  Nombre a verificar.
        id_actual (int):  ID a ignorar (para ediciones).

    Returns:
        bool: True si existe otro producto con ese nombre.
    """
    nombre_lower = nombre.lower()

    for p in productos:
        if nombre_lower == p["nombre"].lower() and p["id"] != id_actual:
            return True
    return False

def editar_producto(productos: list, id_a_editar: int) -> bool:
    """
    Edita un producto existente.

    Args:
        productos    (list): Lista completa de productos.
        id_a_editar  (int):  ID del producto a editar.

    Returns:
        bool: True si se editó correctamente, False si no existía.
    """
    producto = buscar_por_id(productos, id_a_editar)

    if not producto:
        return False

    print("\n  --- Editar producto ---")
    print(f"  Valores actuales:")
    print(f"    Nombre: {producto['nombre']}")
    print(f"    Categoría: {producto['categoria']}")
    print(f"    Precio: ${producto['precio']}")

    # Pedir nuevos valores (opcional, puede dejar en blanco para no cambiar)
    nuevo_nombre = input("\n  Nuevo nombre (presiona Enter para mantener): ").strip()
    if nuevo_nombre:
        if existe_nombre(productos, nuevo_nombre, id_a_editar):
            print(f"  ⚠️  Ya existe otro producto con el nombre '{nuevo_nombre}'.")
            return False
        producto["nombre"] = nuevo_nombre

    nueva_categoria = input("  Nueva categoría (presiona Enter para mantener): ").strip()
    if nueva_categoria:
        producto["categoria"] = nueva_categoria

    nuevo_precio_str = input("  Nuevo precio (presiona Enter para mantener): ").strip()
    if nuevo_precio_str:
        try:
            nuevo_precio = float(nuevo_precio_str)
            if nuevo_precio < 0.01:
                print("  El precio debe ser mayor a 0.")
                return False
            producto["precio"] = nuevo_precio
        except ValueError:
            print("  El precio ingresado no es válido.")
            return False

    return True
