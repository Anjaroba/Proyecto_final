from . import menu
from . import productos as prod
from . import persistencia as db

def accion_agregar(lista_productos: list) -> None:
    """agregar uno o más productos."""
    while True:
        nuevo_id = db.proximo_id(lista_productos)
        nuevo    = prod.crear_producto(lista_productos, nuevo_id)

        guardado = db.insertar_producto(nuevo)
        if guardado:
            nuevo["id"] = guardado["id"]
            print(f"\n  ✅ '{nuevo['nombre']}' agregado y guardado (ID: {nuevo['id']}).")
            db.crear_respaldo(lista_productos)
        else:
            print("\n  ⚠️  Producto en memoria pero no se pudo guardar en disco.")

        if not menu.preguntar_continuar("agregar"):
            break


def accion_ver(lista_productos: list) -> None:
    """Muestra todos los productos."""
    print("\n  === LISTA DE PRODUCTOS ===")
    menu.mostrar_lista_productos(lista_productos)


def accion_buscar(lista_productos: list) -> None:
    """buscar productos por nombre."""
    while True:
        termino     = menu.pedir_termino_busqueda()
        encontrados = prod.buscar_por_nombre(lista_productos, termino)

        if encontrados:
            print(f"\n  Se encontraron {len(encontrados)} resultado(s):")
            menu.mostrar_lista_productos(encontrados)
        else:
            print(f"\n  ⚠️  No se encontraron productos con '{termino}'.")

        if not menu.preguntar_continuar("buscar"):
            break


def accion_eliminar(lista_productos: list) -> None:
    """eliminar un producto por ID."""
    if not lista_productos:
        print("\n  ⚠️  No hay productos para eliminar.")
        return

    menu.mostrar_lista_productos(lista_productos)

    while True:
        id_elegido = menu.pedir_id_eliminar()
        producto   = prod.buscar_por_id(lista_productos, id_elegido)

        if not producto:
            print(f"\n  ❌ No existe ningún producto con ID {id_elegido}.")
        else:
            print("\n  Producto encontrado:")
            menu.mostrar_producto(producto)

            if menu.confirmar_eliminacion(producto["nombre"]):
                prod.eliminar_por_id(lista_productos, id_elegido)
                if db.eliminar_por_id(lista_productos, id_elegido):
                    db.crear_respaldo(lista_productos)
                    print(f"\n  ✅ Producto eliminado correctamente.")
                else:
                    print("\n  ⚠️  No se pudo eliminar el producto.")
            else:
                print("\n  Operación cancelada.")

        if not menu.preguntar_continuar("eliminar"):
            break


def accion_editar(lista_productos: list) -> None:
    """editar un producto por ID."""
    if not lista_productos:
        print("\n  ⚠️  No hay productos para editar.")
        return

    menu.mostrar_lista_productos(lista_productos)

    while True:
        id_elegido = menu.pedir_id_editar()
        producto   = prod.buscar_por_id(lista_productos, id_elegido)

        if not producto:
            print(f"\n  ❌ No existe ningún producto con ID {id_elegido}.")
        else:
            print("\n  Producto encontrado:")
            menu.mostrar_producto(producto)

            if prod.editar_producto(lista_productos, id_elegido):
                if db.actualizar_producto(lista_productos, producto):
                    db.crear_respaldo(lista_productos)
                    print(f"\n  ✅ Producto editado y guardado correctamente.")
                else:
                    print("\n  ⚠️  No se pudo guardar el producto editado.")
            else:
                print("\n  ⚠️  No se pudo editar el producto.")

        if not menu.preguntar_continuar("editar"):
            break


def accion_buscar_categoria(lista_productos: list) -> None:
    """buscar productos por categoría."""
    while True:
        categoria   = menu.pedir_categoria_busqueda()
        encontrados = prod.buscar_por_categoria(lista_productos, categoria)

        if encontrados:
            print(f"\n  Se encontraron {len(encontrados)} producto(s) en la categoría '{categoria}':")
            menu.mostrar_lista_productos(encontrados)
        else:
            print(f"\n  ⚠️  No se encontraron productos en la categoría '{categoria}'.")

        if not menu.preguntar_continuar("buscar por categoría"):
            break


def accion_respaldo(lista_productos: list) -> None:
    """Crea una copia de respaldo de los productos actuales."""
    if db.crear_respaldo(lista_productos):
        print("\n  ✅ Respaldo guardado en 'backup/productos.json'.")
    else:
        print("\n  ⚠️  No se pudo crear el respaldo.")


def main() -> None:
    """Función principal del sistema de gestión de productos."""
    db.crear_tabla()
    lista_productos = db.obtener_todos()
    print(f"\n Sistema iniciado. {len(lista_productos)} producto(s) cargado(s).")
    while True:
        menu.mostrar_menu()
        opcion = menu.pedir_opcion()

        if opcion == "1":
            accion_agregar(lista_productos)
        elif opcion == "2":
            accion_ver(lista_productos)
        elif opcion == "3":
            accion_buscar(lista_productos)
        elif opcion == "4":
            accion_editar(lista_productos)
        elif opcion == "5":
            accion_buscar_categoria(lista_productos)
        elif opcion == "6":
            accion_eliminar(lista_productos)
        elif opcion == "7":
            accion_respaldo(lista_productos)
        elif opcion == "8":
            print("\n Hasta luego")
            break
        else:
            print("\n Opción inválida. Ingresa un número del 1 al 8")

if __name__ == "__main__":
    main()
