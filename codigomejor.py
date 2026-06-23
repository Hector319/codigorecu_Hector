'''
                        Análisis teórico del código

1. Estructura elegida: Diccionario de diccionarios.
   - Clave: Nombre del producto. Valor: Datos (categoría, precio, stock).
   - Por qué: Es mucho mejor que una lista. En una lista hay que recorrer todo 
     con un bucle hasta dar con el producto. Con el diccionario vas directo 
     al artículo usando su nombre como clave.

2. Complejidad temporal:
   - Buscar o modificar stock exacto: $O(1)$ de media. Da igual si hay 10 o 
     10.000 artículos, se accede al momento a través de la clave.
   - Búsqueda parcial: $O(N)$. Hay que recorrer el diccionario entero con un 
     bucle `for` para ver qué nombres contienen el texto buscado.

3. Ideas para millones de productos (Escalabilidad):
   - Base de datos: El JSON carga todo en la RAM y el PC petaría. Usaría 
     Bases de Datos como SQLite o PostgreSQL.
   - Índices (B-Trees): Para hacer búsquedas instantáneas por nombre o categoría.
   - Buscador avanzado: Sistemas de texto indexado (Full-Text Search) para 
     que las búsquedas parciales no ralenticen el programa.
   - Paginación: Mostrar los resultados en páginas (de 30 en 30) para no 
     saturar la pantalla.
'''

import json
import os

# Archivo donde guardamos las cosas por defecto
FICHERO = "inventario.json"

# Función para leer los datos del archivo al arrancar
def cargar_inventario(ruta_fichero: str) -> dict:
    if not os.path.exists(ruta_fichero):
        print(f"\n[!] El archivo '{ruta_fichero}' no existe todavía. Empezamos con inventario vacío.")
        return {}
    
    try:
        with open(ruta_fichero, 'r', encoding='utf-8') as f:
            datos = json.load(f)
            print(f"\n> OK: Se han cargado {len(datos)} productos del archivo.")
            return datos
    except:
        print("\n> ERROR: El archivo está corrupto o tiene fallos de formato. Se inicia vacío.")
        return {}

# Función para guardar todo en el JSON y no perder nada
def guardar_inventario(inventario: dict, ruta_fichero: str) -> None:
    try:
        with open(ruta_fichero, 'w', encoding='utf-8') as f:
            json.dump(inventario, f, ensure_ascii=False, indent=4)
        print(f"\n> OK: Inventario guardado en '{ruta_fichero}'.")
    except Exception as e:
        print(f"\n> ERROR: No se han podido guardar los datos: {e}")

# Añadir un artículo validando que los datos tengan sentido
def añadir_producto(inventario: dict) -> None:
    print("\n--- REGISTRAR NUEVO PRODUCTO ---")
    nombre = input("Nombre del artículo: ").strip()
    
    if nombre == "":
        print("> ERROR: Tienes que poner un nombre obligatorio.")
        return
    
    if nombre in inventario:
        print(f"> ERROR: El producto '{nombre}' ya existe. Si quieres cambiar el stock usa la opción 3.")
        return
        
    cat = input("Categoría (Intro para General): ").strip()
    if not cat:
        cat = "General"
        
    # Validamos precio (tiene que ser número y mayor que 0)
    try:
        precio = float(input("Precio por unidad (€): "))
        if precio <= 0:
            print("> ERROR: El precio no puede ser 0 o negativo.")
            return
    except ValueError:
        print("> ERROR: Pon un número válido para el precio.")
        return

    # Validamos stock inicial (entero y no negativo)
    try:
        stock = int(input("Unidades iniciales en stock: "))
        if stock < 0:
            print("> ERROR: El stock no puede ser un número negativo.")
            return
    except ValueError:
        print("> ERROR: El stock tiene que ser un número entero.")
        return

    # Guardamos en el diccionario principal
    inventario[nombre] = {
        "categoria": cat,
        "precio": precio,
        "stock": stock
    }
    print(f"\n> OK: {nombre} se ha guardado correctamente.")

# Modificar el stock sumando o restando unidades
def actualizar_stock(inventario: dict) -> None:
    print("\n--- MODIFICAR STOCK ---")
    nombre = input("Introduce el nombre exacto del producto: ").strip()
    
    if nombre not in inventario:
        print("> ERROR: Ese producto no está en el inventario.")
        return
        
    print(f"Stock actual de {nombre}: {inventario[nombre]['stock']} unidades.")
    
    try:
        cambio = int(input("¿Cuántas unidades cambian? (ej: 5 para sumar, -3 para restar): "))
        nuevo_valor = inventario[nombre]['stock'] + cambio
        
        if nuevo_valor < 0:
            print(f"> ERROR: No puedes dejar el stock en negativo (quedaría en {nuevo_valor}).")
            return
            
        inventario[nombre]['stock'] = nuevo_valor
        print(f"\n> OK: Modificado. Nuevo stock de {nombre}: {nuevo_valor} unidades.")
    except ValueError:
        print("> ERROR: Tienes que introducir un número entero.")

# Buscar productos por coincidencia exacta o parcial
def buscar_producto(inventario: dict) -> None:
    print("\n--- BUSCADOR ---")
    texto = input("¿Qué producto buscas? (Puedes poner solo una parte): ").strip().lower()
    
    if not texto:
        print("> ERROR: No has escrito nada para buscar.")
        return
        
    encontrados = []
    
    for nombre, datos in inventario.items():
        if texto in nombre.lower():
            encontrados.append((nombre, datos))
            
    if len(encontrados) == 0:
        print(f"No hay coincidencias para '{texto}'.")
    else:
        print(f"\nSe han encontrado {len(encontrados)} resultados:")
        print("-" * 45)
        for nombre, datos in encontrados:
            print(f"Nombre:    {nombre}")
            print(f"Categoría: {datos['categoria']}")
            print(f"Precio:    {datos['precio']:.2f} €")
            print(f"Stock:     {datos['stock']} uds")
            print("-" * 45)

# Listar artículos con pocas unidades en tienda
def listar_bajo_minimo(inventario: dict) -> None:
    print("\n--- CONTROL DE REPOSICIÓN ---")
    try:
        limite = int(input("Introduce el stock mínimo de alerta: "))
        if limite < 0:
            print("> ERROR: El límite no puede ser negativo.")
            return
    except ValueError:
        print("> ERROR: Pon un número entero.")
        return
        
    alerta = False
    print(f"\nProductos con stock menor a {limite} unidades:")
    print(f"{'Artículo':<22} {'Categoría':<15} {'Stock':<10}")
    print("=" * 50)
    
    for nombre, datos in inventario.items():
        if datos['stock'] < limite:
            print(f"{nombre:<22} {datos['categoria']:<15} {datos['stock']:<10}")
            alerta = True
            
    if not alerta:
        print("¡Todo perfecto! Ningún producto está por debajo del mínimo.")

# Calcular estadísticas y totales del inventario
def generar_informe(inventario: dict) -> None:
    print("\n--- INFORME GLOBAL ---")
    if len(inventario) == 0:
        print("El inventario está vacío. Mete algún producto primero.")
        return
        
    total_items = len(inventario)
    total_dinero = 0.0
    
    prod_caro = ""
    max_precio = -1.0
    
    mas_stock = ""
    max_stock = -1
    
    for nombre, datos in inventario.items():
        # Sumamos el valor monetario (precio * stock)
        total_dinero += datos['precio'] * datos['stock']
        
        # Comprobamos el más caro
        if datos['precio'] > max_precio:
            max_precio = datos['precio']
            prod_caro = nombre
            
        # Comprobamos el que tiene más stock
        if datos['stock'] > max_stock:
            max_stock = datos['stock']
            mas_stock = nombre
            
    print(f"Tipos de productos registrados:     {total_items}")
    print(f"Valor financiero total:             {total_dinero:,.2f} €")
    print(f"El producto más caro:               {prod_caro} ({max_precio:.2f} €/ud)")
    print(f"El que tiene más stock acumulado:   {mas_stock} ({max_stock} uds)")
    print("-" * 45)

# BONUS 1: Gráficos estadísticos con Matplotlib
def ver_graficos_bonus(inventario: dict) -> None:
    try:
        import matplotlib.pyplot as plt
    except ImportError:
        print("\n[!] Falta la librería matplotlib. Instálala en tu consola haciendo: pip install matplotlib")
        return

    if not inventario:
        print("\n No hay datos en el inventario para poder hacer gráficos.")
        return

    # Gráfico 1: Unidades por producto
    articulos = list(inventario.keys())
    stocks = [d['stock'] for d in inventario.values()]

    plt.figure(figsize=(8, 4))
    plt.bar(articulos, stocks, color='#3b7a57', edgecolor='black')
    plt.title('Stock por cada artículo')
    plt.xlabel('Productos')
    plt.ylabel('Unidades')
    plt.xticks(rotation=25, ha='right')
    plt.tight_layout()
    print("\n Mostrando gráfico de stocks. Ciérralo para ver el siguiente...")
    plt.show()

    # Gráfico 2: Dinero total por categorías
    pasta_categoria = {}
    for d in inventario.values():
        c = d['categoria']
        subtotal = d['precio'] * d['stock']
        pasta_categoria[c] = pasta_categoria.get(c, 0.0) + subtotal

    cats = list(pasta_categoria.keys())
    valores = list(pasta_categoria.values())

    plt.figure(figsize=(8, 4))
    plt.bar(cats, valores, color='#a2625d', edgecolor='black')
    plt.title('Valor acumulado por Categoría (€)')
    plt.xlabel('Categorías')
    plt.ylabel('Euros (€)')
    plt.tight_layout()
    print(" Mostrando gráfico de valor económico...")
    plt.show()

# BONUS 2: Panel de Interfaz Gráfica con PySimpleGUI
def abrir_gui_bonus(inventario: dict) -> None:
    try:
        import PySimpleGUI as sg
    except ImportError:
        print("\n[!] Falta la librería pysimplegui. Instálala haciendo: pip install pysimplegui")
        return

    # Estilo básico de sistema para que parezca una ventana nativa normal
    sg.theme("SystemDefault")

    layout = [
        [sg.Text("Panel de Control - Inventario UAX", font=("Arial", 13, "bold"))],
        [sg.Text("Lista de productos en sistema:")],
        [sg.Listbox(values=[], size=(60, 9), key="-LISTA-", font=("Courier New", 10))],
        [sg.Button("Refrescar Lista"), sg.Button("Resumen Rápido")],
        
        [sg.Frame("Añadir / Modificar Producto", [
            [sg.Text("Nombre:"), sg.Input(key="-NOM-", size=(18)), 
             sg.Text("Categoría:"), sg.Input(key="-CAT-", size=(12))],
            [sg.Text("Precio (€):"), sg.Input(key="-PRE-", size=(8)), 
             sg.Text("Stock:"), sg.Input(key="-STK-", size=(8))],
            [sg.Button("Guardar Nuevo", button_color="green"), 
             sg.Button("Cambiar Stock", button_color="blue")]
        ], pad=(0, 10))],
        
        [sg.Button("Cerrar Ventana y volver a consola", button_color="red")]
    ]

    ventana = sg.Window("Gestor de Inventario", layout, finalize=True)

    def actualizar_lista_visual():
        lineas = []
        for n, d in inventario.items():
            lineas.append(f"{n:<15} | Cat: {d['categoria']:<10} | {d['precio']:>5.2f}€ | Stock: {d['stock']} uds")
        ventana["-LISTA-"].update(lineas)

    actualizar_lista_visual()

    # Bucle de eventos de la ventana
    while True:
        evento, valores = ventana.read()
        
        if evento in (sg.WINDOW_CLOSED, "Cerrar Ventana y volver a consola"):
            break
            
        if evento == "Refrescar Lista":
            actualizar_lista_visual()
            
        elif evento == "Resumen Rápido":
            if not inventario:
                sg.popup("Inventario vacío", "No hay productos metidos.")
            else:
                total_p = len(inventario)
                dinero = sum(d['precio'] * d['stock'] for d in inventario.values())
                sg.popup("Info", f"Productos: {total_p}\nTotal valor: {dinero:,.2f} €")
                
        elif evento == "Guardar Nuevo":
            n = valores["-NOM-"].strip()
            c = valores["-CAT-"].strip() or "General"
            
            if not n:
                sg.popup_error("Error", "El nombre es obligatorio.")
                continue
            if n in inventario:
                sg.popup_error("Error", "Este producto ya existe.")
                continue
                
            try:
                p = float(valores["-PRE-"])
                s = int(valores["-STK-"])
                if p <= 0 or s < 0:
                    sg.popup_error("Error", "El precio debe ser > 0 y el stock >= 0.")
                    continue
                
                inventario[n] = {"categoria": c, "precio": p, "stock": s}
                actualizar_lista_visual()
            except ValueError:
                sg.popup_error("Error", "Pon números válidos.")
                
        elif evento == "Cambiar Stock":
            n = valores["-NOM-"].strip()
            if n not in inventario:
                sg.popup_error("Error", "El producto no existe en la lista.")
                continue
                
            try:
                unidades = int(valores["-STK-"])
                calculo = inventario[n]["stock"] + unidades
                if calculo < 0:
                    sg.popup_error("Error", "El stock final no puede quedar negativo.")
                    continue
                
                inventario[n]["stock"] = calculo
                actualizar_lista_visual()
            except ValueError:
                sg.popup_error("Error", "Pon un número entero en el campo Stock.")

    ventana.close()

# Menú principal interactivo
def main():
    inventario = cargar_inventario(FICHERO)
    
    while True:
        print("\n=======================================")
        print("        MENÚ GESTIÓN INVENTARIO")
        print("=======================================")
        print("1. Cargar datos desde un archivo")
        print("2. Registrar un producto nuevo")
        print("3. Cambiar stock de un producto")
        print("4. Buscar un artículo")
        print("5. Ver productos bajo mínimos")
        print("6. Sacar informe estadístico")
        print("7. [BONUS] Ver gráficos (Matplotlib)")
        print("8. [BONUS] Abrir panel de ventanas (GUI)")
        print("9. Guardar todo y cerrar")
        print("=======================================")
        
        opcion = input("Elige una opción (1-9): ").strip()
        
        if opcion == "1":
            ruta = input(f"Introduce ruta del archivo (Intro para usar por defecto '{FICHERO}'): ").strip()
            if not ruta:
                ruta = FICHERO
            inventario = cargar_inventario(ruta)
        elif opcion == "2":
            añadir_producto(inventario)
        elif opcion == "3":
            actualizar_stock(inventario)
        elif opcion == "4":
            buscar_producto(inventario)
        elif opcion == "5":
            listar_bajo_minimo(inventario)
        elif opcion == "6":
            generar_informe(inventario)
        elif opcion == "7":
            ver_graficos_bonus(inventario)
        elif opcion == "8":
            abrir_gui_bonus(inventario)
        elif opcion == "9":
            print("\nGuardando cambios antes de salir...")
            guardar_inventario(inventario, FICHERO)
            print("¡Hasta luego!")
            break
        else:
            print("\n[!] Opción incorrecta. Elige un número del 1 al 9.")

if __name__ == "__main__":
    main()