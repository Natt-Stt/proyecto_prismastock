# ---------------------------------------------------------------------
# PARTE 1: FUNCIONES MATEMÁTICAS
# ---------------------------------------------------------------------

def sumar_filas(matriz):
    """Suma cada fila de una matriz productos x días."""
    return [sum(fila) for fila in matriz]


def calcular_existencias_finales(iniciales, ventas, reposiciones):
    """Calcula Mf = Mi - Mv + Mr término a término."""
    if not (len(iniciales) == len(ventas) == len(reposiciones)):
        raise ValueError("Los tres vectores deben tener la misma dimensión.")
    return [
        inicial - venta + reposicion
        for inicial, venta, reposicion in zip(iniciales, ventas, reposiciones)
    ]


def consumo_promedio(ventas_acumuladas, dias):
    """Calcula c = ventas acumuladas / número de días."""
    if dias <= 0:
        raise ValueError("El número de días debe ser mayor que cero.")
    return ventas_acumuladas / dias


def inventario_en_el_tiempo(inventario_inicial, consumo, tiempo):
    """Función afín decreciente I(t) = I0 - c*t."""
    return inventario_inicial - consumo * tiempo


def dias_hasta_minimo(inventario, consumo, stock_minimo):
    """Calcula t = (inventario - stock_minimo) / c.

    Si el stock ya está en el mínimo o bajo él, devuelve 0 (no hay días negativos).
    """
    if consumo <= 0:
        return None
    return max((inventario - stock_minimo) / consumo, 0)


def dias_hasta_agotarse(inventario, consumo):
    """Calcula t = inventario / c."""
    if consumo <= 0:
        return None
    return inventario / consumo


def clasificar_estado(inventario, stock_minimo, dias_minimo):
    if inventario <= stock_minimo:
        return "ALERTA CRÍTICA"
    if dias_minimo is not None and dias_minimo <= 2:
        return "ALERTA PREVENTIVA"
    return "Normal"


def primer_dia_sin_stock(inicial, ventas_fila, reposiciones_fila):
    """Devuelve el primer día (desde 1) en que el stock quedaría negativo, o None.

    Se asume que la reposición de un día llega antes de las ventas de ese día.
    """
    stock = inicial
    for dia, (venta, reposicion) in enumerate(zip(ventas_fila, reposiciones_fila), start=1):
        stock += reposicion - venta
        if stock < 0:
            return dia
    return None


def ajustar_movimientos(anteriores, codigos, dias):
    """Arma la matriz productos x días a partir de lo ya ingresado por código.

    Conserva los valores de los productos que siguen en el catálogo y completa
    con 0 los productos o días nuevos; si el período se acorta, recorta.
    """
    return [
        ([int(v) for v in anteriores.get(codigo, [])] + [0] * dias)[:dias]
        for codigo in codigos
    ]


def analizar_periodo(iniciales, stocks_minimos, stocks_optimos,
                     ventas, reposiciones, dias):
    """Calcula todos los resultados del período, un diccionario por producto."""
    for i in range(len(iniciales)):
        dia = primer_dia_sin_stock(iniciales[i], ventas[i], reposiciones[i])
        if dia is not None:
            raise ValueError(
                f"Las ventas del producto {i + 1} superan su stock el día {dia}."
            )
    vendidas = sumar_filas(ventas)
    recibidas = sumar_filas(reposiciones)
    finales = calcular_existencias_finales(iniciales, vendidas, recibidas)

    resultados = []
    for i in range(len(iniciales)):
        consumo = consumo_promedio(vendidas[i], dias)
        d_minimo = dias_hasta_minimo(finales[i], consumo, stocks_minimos[i])
        resultados.append({
            "inicial": iniciales[i],
            "vendidas": vendidas[i],
            "recibidas": recibidas[i],
            "final": finales[i],
            "consumo": consumo,
            "dias_minimo": d_minimo,
            "dias_agotamiento": dias_hasta_agotarse(finales[i], consumo),
            "estado": clasificar_estado(finales[i], stocks_minimos[i], d_minimo),
            "comprar": max(stocks_optimos[i] - finales[i], 0),
        })
    return resultados


# ---------------------------------------------------------------------
# PARTE 2: ENTRADA POR CONSOLA
# ---------------------------------------------------------------------

def pedir_entero(mensaje, minimo=0, maximo=None):
    while True:
        try:
            valor = int(input(mensaje).strip())
            if valor < minimo:
                print(f"Debe ingresar un número entero mayor o igual a {minimo}.")
                continue
            if maximo is not None and valor > maximo:
                print(f"No puede ser mayor que {maximo}.")
                continue
            return valor
        except ValueError:
            print("Ingrese solo números enteros.")


def pedir_texto(mensaje):
    while True:
        texto = input(mensaje).strip()
        if texto:
            return texto
        print("Este dato no puede quedar vacío.")


def ingresar_productos():
    print("\n=== REGISTRO DE PRODUCTOS ===")
    cantidad = pedir_entero("¿Cuántos productos desea registrar? ", 1)
    codigos, nombres, iniciales = [], [], []
    stocks_minimos, stocks_optimos = [], []

    for indice in range(cantidad):
        print(f"\n--- Producto {indice + 1} de {cantidad} ---")
        codigo = pedir_texto("Código (ej.: P01): ").upper()
        while codigo in codigos:
            codigo = pedir_texto("Ese código ya existe. Ingrese otro: ").upper()
        codigos.append(codigo)
        nombre = pedir_texto("Nombre (ej.: Arroz 1kg): ")
        while nombre.lower() in (n.lower() for n in nombres):
            nombre = pedir_texto("Ese nombre ya existe. Ingrese otro: ")
        nombres.append(nombre)
        iniciales.append(pedir_entero("Cantidad inicial en bodega: "))
        minimo = pedir_entero("Stock mínimo de seguridad: ")
        stocks_minimos.append(minimo)
        stocks_optimos.append(
            pedir_entero(
                "Stock óptimo (debe ser mayor que el mínimo): ",
                minimo=minimo + 1,
            )
        )

    return codigos, nombres, iniciales, stocks_minimos, stocks_optimos


def ingresar_movimientos(nombres, dias, iniciales):
    """Pide reposiciones y ventas de cada día.

    La reposición se pide primero porque llega antes de vender, y no se
    acepta vender más de lo que hay en bodega.
    """
    ventas = [[0] * dias for _ in nombres]
    reposiciones = [[0] * dias for _ in nombres]
    stock = list(iniciales)

    print("\n=== REGISTRO DIARIO ===")
    for dia in range(dias):
        print(f"\n--- Día {dia + 1} de {dias} ---")
        for indice, nombre in enumerate(nombres):
            reposiciones[indice][dia] = pedir_entero(
                f"{nombre} - unidades recibidas: "
            )
            stock[indice] += reposiciones[indice][dia]
            ventas[indice][dia] = pedir_entero(
                f"{nombre} - unidades vendidas (hay {stock[indice]}): ",
                maximo=stock[indice],
            )
            stock[indice] -= ventas[indice][dia]
    return ventas, reposiciones


# ---------------------------------------------------------------------
# PARTE 3: PRESENTACIÓN EN CONSOLA
# ---------------------------------------------------------------------

def mostrar_matriz(titulo, matriz, nombres, dias):
    print(f"\n{titulo}")
    encabezado = f"{'Producto':<16}" + "".join(
        f"{'Día ' + str(dia + 1):>8}" for dia in range(dias)
    )
    print(encabezado)
    for indice, nombre in enumerate(nombres):
        print(
            f"{nombre:<16}"
            + "".join(f"{valor:>8}" for valor in matriz[indice])
        )


def mostrar_resultados(
    codigos,
    nombres,
    iniciales,
    ventas_acumuladas,
    reposiciones_acumuladas,
    existencias_finales,
    estados,
):
    print("\n=== TABLA RESUMEN DEL PERÍODO ===")
    print(
        f"{'Código':<8}{'Producto':<16}{'Inicial':>8}{'Ventas':>8}"
        f"{'Repos.':>8}{'Final':>8}  Estado"
    )
    for indice, codigo in enumerate(codigos):
        print(
            f"{codigo:<8}{nombres[indice]:<16}{iniciales[indice]:>8}"
            f"{ventas_acumuladas[indice]:>8}{reposiciones_acumuladas[indice]:>8}"
            f"{existencias_finales[indice]:>8}  {estados[indice]}"
        )


def procesar_periodo(codigos, nombres, iniciales, stocks_minimos,
                     stocks_optimos, ventas, reposiciones, dias):
    mostrar_matriz("Matriz de VENTAS", ventas, nombres, dias)
    mostrar_matriz("Matriz de REPOSICIONES", reposiciones, nombres, dias)

    res = analizar_periodo(iniciales, stocks_minimos, stocks_optimos,
                           ventas, reposiciones, dias)
    vendidas = [r["vendidas"] for r in res]
    recibidas = [r["recibidas"] for r in res]
    existencias = [r["final"] for r in res]
    estados = [r["estado"] for r in res]

    mostrar_resultados(codigos, nombres, iniciales, vendidas,
                       recibidas, existencias, estados)
    print(f"\nTotal vendido: {sum(vendidas)} unidades")
    print(f"Existencias finales: {sum(existencias)} unidades")

    mayor = max(vendidas) if vendidas else 0
    if mayor > 0:
        indice = vendidas.index(mayor)
        print(f"Producto más vendido: {nombres[indice]} ({mayor} unidades)")

    for indice, nombre in enumerate(nombres):
        r = res[indice]
        if r["estado"] == "Normal":
            continue
        print(f"\n[{r['estado']} DE REPOSICIÓN]")
        print(f"Producto: {codigos[indice]} - {nombre}")
        print(
            f"Stock actual: {r['final']} "
            f"(nivel mínimo: {stocks_minimos[indice]}), "
            f"comprar {r['comprar']} unidades."
        )
        if r["final"] <= stocks_minimos[indice]:
            print("Ya está en el stock mínimo o bajo él.")
        elif r["dias_minimo"] is not None:
            print(f"Días hasta el mínimo: {r['dias_minimo']:.2f}")
        if r["dias_agotamiento"] is not None:
            print(f"Días hasta el agotamiento: {r['dias_agotamiento']:.2f}")

    print("\n=== PROYECCIÓN I(t) = Mf - c*t (7 días) ===")
    for indice, nombre in enumerate(nombres):
        valores = [
            round(max(inventario_en_el_tiempo(existencias[indice],
                                              res[indice]["consumo"], dia), 0), 2)
            for dia in range(8)
        ]
        print(f"{nombre:<16}: {valores}")

    return existencias


# ---------------------------------------------------------------------
# PARTE 4: DATOS DEMO Y PROGRAMA PRINCIPAL
# ---------------------------------------------------------------------

def datos_demo():
    codigos = ["P01", "P02", "P03"]
    nombres = ["Arroz 1kg", "Aceite 1L", "Azúcar 1kg"]
    iniciales = [50, 30, 20]
    stocks_minimos = [20, 25, 15]
    stocks_optimos = [60, 40, 30]
    ventas = [
        [3, 2, 3, 2, 2],
        [2, 1, 2, 2, 1],
        [1, 2, 0, 1, 1],
    ]
    reposiciones = [
        [0, 0, 10, 0, 0],
        [0, 5, 0, 0, 0],
        [0, 0, 0, 0, 0],
    ]
    return codigos, nombres, iniciales, stocks_minimos, stocks_optimos, ventas, reposiciones, 5


def main():
    print("=" * 60)
    print("PRISMASTOCK - Control y proyección de inventario")
    print("=" * 60)
    print("1) Ejecutar demostración")
    print("2) Ingresar mis propios productos")
    opcion = pedir_entero("Elija una opción: ", 1)
    while opcion not in (1, 2):
        opcion = pedir_entero("Opción inválida. Elija 1 o 2: ", 1)

    if opcion == 1:
        datos = datos_demo()
        codigos, nombres, iniciales, stocks_minimos, stocks_optimos, ventas, reposiciones, dias = datos
    else:
        codigos, nombres, iniciales, stocks_minimos, stocks_optimos = ingresar_productos()
        dias = pedir_entero("¿Cuántos días tiene el período? ", 1)
        ventas, reposiciones = ingresar_movimientos(nombres, dias, iniciales)

    periodo = 1
    while True:
        print(f"\n{'=' * 60}\nRESULTADOS DEL PERÍODO {periodo}\n{'=' * 60}")
        iniciales = procesar_periodo(
            codigos,
            nombres,
            iniciales,
            stocks_minimos,
            stocks_optimos,
            ventas,
            reposiciones,
            dias,
        )
        repetir = input(
            "\n¿Registrar otro período con este stock como inicial? (s/n): "
        ).strip().lower()
        if repetir != "s":
            break
        periodo += 1
        dias = pedir_entero("Días del nuevo período: ", 1)
        ventas, reposiciones = ingresar_movimientos(nombres, dias, iniciales)

    print("\nGracias por usar PrismaStock.")


if __name__ == "__main__":
    main()
