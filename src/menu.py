
from . import utils
from datetime import datetime


def formatear_fecha(fecha_str: str) -> str:
    """Fecha'YYYY-MM-DD HH:MM:SS' -> 'dd/mm/aaaa - hh:mm'"""
    if not fecha_str:
        return "N/A"
    try:
        dt = datetime.strptime(fecha_str, "%Y-%m-%d %H:%M:%S")
        return dt.strftime("%d/%m/%Y - %H:%M")
    except Exception:
        return fecha_str

def mostrar_menu() -> None:
    """ Muestra del menu """
    print("\n" + "=" * 50)
    print("             SISTEMA DE GESTION DE PRODUCTOS ")
    print("=" * 50)
    print("1. Agregar producto")
    print("2. Ver producto")
    print("3. Buscar producto")
    print("4. Editar producto")
    print("5. Buscar por categoría")
    print("6. Eliminar producto")
    print("7. Generar respaldo")
    print("8. Salir")
   

def pedir_opcion() -> str:
    """ pide y devuelve una opcion elegida por un usuario"""
    return input("Seleccione una opcion (1-8): ")

def preguntar_continuar(accion: str) -> bool:
    """
    
    """
    return utils.preguntar_si_no(f"¿Queres {accion} otro producto?")

def mostrar_producto(producto: dict) -> None:
    """
    Muestra los datos de un producto.
    """
    print("\n" + "─" * 70)
    fecha = formatear_fecha(producto.get('fecha_creacion'))
    print(f"  🔹 {'ID':<16}: {producto['id']}")
    print(f"  📝 {'Nombre':<16}: {producto['nombre']}")
    print(f"  📦 {'Categoría':<16}: {producto['categoria']}")
    print(f"  💰 {'Precio':<16}: ${producto['precio']:.2f}")
    print(f"  📅 {'Fecha Creación':<16}: {fecha}")
    print("─" * 70)

def mostrar_lista_productos(productos: list) -> None:
    """
    Muestra todos los productos

    
    """
    if not productos:
        print("\n No hay productos cargados.")
        return

    print("\n" + "=" * 80)
    print(f"  📋 LISTA DE PRODUCTOS - Total: {len(productos)}")
    print("=" * 80)

    for p in productos:
        fecha = formatear_fecha(p.get('fecha_creacion'))

        # Separador y bloque de producto
        print("\n" + "─" * 80)
        print(f"    🔹 {'ID':<12}: {p['id']}")
        print(f"    📝 {'Nombre':<12}: {p['nombre']}")
        print(f"    📦 {'Categoría':<12}: {p['categoria']}")
        print(f"    💰 {'Precio':<12}: ${p['precio']:.2f}")
        print(f"    📅 {'Fecha Creación':<12}: {fecha}")

    print("\n" + "=" * 80)
    print(f"  Total de productos: {len(productos)}")
    print("=" * 80 + "\n")

def pedir_id_eliminar() -> int:
    """
    Pide el ID del producto a eliminar
    """
    return utils.validar_int(f"\nIngresá el ID del producto a eliminar: ",minimo=1)

def pedir_id_editar() -> int:
    """
    Pide el ID del producto a editar
    """
    return utils.validar_int(f"\nIngresá el ID del producto a editar: ",minimo=1)

def pedir_categoria_busqueda() -> str:
    """
    Pide la categoría a buscar
    """
    return utils.validar_str(f"\n Ingresa la categoría a buscar: ", campo="categoría")

def confirmar_eliminacion(nombre:str) -> bool:
    """
    Pide confirmacion antes de eliminar un producto
    """
    return utils.preguntar_si_no(f"\n¿Confirmas que queres eliminar '{nombre}'? ")

def pedir_termino_busqueda() -> str:
    """
    Pide el termino de busqueda al usuarios
    """
    return utils.validar_str("\n Ingresa el nombre a buscar: ", campo="término de busqueda")
