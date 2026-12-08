"""Generador del dataset sintético de una cadena retail en Panamá.

Produce siete tablas (hechos y dimensiones) para el reporte de Power BI.
Es una versión de referencia: con la misma semilla siempre da el mismo
resultado, pero no reproduce byte a byte los CSV de la carpeta data/.

Uso:
    python scripts/generar_dataset.py [carpeta_de_salida]
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

SEED = 42
N_VENTAS = 18_000
N_CLIENTES = 800

MESES = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio",
         "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"]
DIAS = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]


def temporada(d: pd.Timestamp) -> str:
    if (d.month == 11 and d.day >= 20) or (d.month == 12 and d.day <= 24):
        return "Navidad/Black Friday"
    if d.month == 2 and d.day <= 14:
        return "San Valentín"
    if d.month == 1 and d.day <= 15:
        return "Rebajas Enero"
    if d.month in (2, 3) and d.day <= 15:
        return "Vuelta a Clases"
    return "Regular"


def crear_calendario() -> pd.DataFrame:
    fechas = pd.date_range("2023-01-01", "2024-12-31", freq="D")
    cal = pd.DataFrame({"Fecha": fechas})
    cal["Año"] = cal["Fecha"].dt.year
    cal["Mes"] = cal["Fecha"].dt.month
    cal["MesNombre"] = cal["Mes"].map(lambda m: MESES[m - 1])
    cal["Trimestre"] = "Q" + cal["Fecha"].dt.quarter.astype(str)
    cal["DiaSemana"] = cal["Fecha"].dt.weekday.map(lambda d: DIAS[d])
    cal["EsFinDeSemana"] = cal["Fecha"].dt.weekday >= 5
    cal["Temporada"] = cal["Fecha"].map(temporada)
    return cal


def crear_tiendas() -> pd.DataFrame:
    datos = [
        ("T01", "Multiplaza Panamá", "Panamá", "Física", 850),
        ("T02", "Albrook Mall", "Panamá", "Física", 1200),
        ("T03", "Metromall", "Panamá Este", "Física", 700),
        ("T04", "Westland Mall", "Panamá Oeste", "Física", 650),
        ("T05", "David Centro", "Chiriquí", "Física", 500),
        ("T06", "Santiago Plaza", "Veraguas", "Física", 380),
        ("T07", "Colón Centro", "Colón", "Física", 420),
        ("T08", "La Chorrera", "Panamá Oeste", "Física", 400),
        ("T09", "Chitré Plaza", "Herrera", "Física", 350),
        ("T10", "Tienda Online", "Nacional", "Online", None),
    ]
    return pd.DataFrame(datos, columns=["TiendaID", "Nombre", "Region", "Tipo", "Metros2"])


def crear_productos(rng: np.random.Generator) -> pd.DataFrame:
    categorias = {
        "Ropa": ["Camisetas", "Pantalones", "Vestidos", "Chaquetas", "Ropa Interior"],
        "Calzado": ["Zapatillas", "Sandalias", "Botas", "Zapatos Formales"],
        "Electrónica": ["Audífonos", "Cargadores", "Smartwatch", "Parlantes"],
        "Hogar": ["Cocina", "Decoración", "Textil Hogar", "Organización"],
        "Belleza": ["Cuidado Facial", "Maquillaje", "Perfumería", "Cuidado Capilar"],
        "Deportes": ["Ropa Deportiva", "Accesorios Fitness", "Balones"],
    }
    marcas = ["Andina", "Norte", "Vertex", "Loom", "Kairo", "Bravva", "Solstice", "Umbra"]
    filas = []
    for cat, subs in categorias.items():
        for sub in subs:
            for _ in range(int(rng.integers(3, 6))):
                costo = round(float(rng.uniform(4, 60)), 2)
                precio = round(costo * float(rng.uniform(1.6, 2.8)), 2)
                filas.append({
                    "ProductoID": f"P{len(filas) + 1:04d}",
                    "Categoria": cat,
                    "Subcategoria": sub,
                    "Marca": str(rng.choice(marcas)),
                    "CostoUnitario": costo,
                    "PrecioUnitario": precio,
                })
    return pd.DataFrame(filas)


def crear_clientes(rng: np.random.Generator) -> pd.DataFrame:
    nombres = ["María", "José", "Carlos", "Ana", "Luis", "Carmen", "Juan", "Rosa",
               "Pedro", "Laura", "Miguel", "Sofía", "Diego", "Valentina", "Ricardo",
               "Gabriela", "Fernando", "Patricia", "Eduardo", "Camila", "Andrés",
               "Isabella", "Rafael", "Daniela", "Jorge", "Paola"]
    apellidos = ["Rodríguez", "González", "Pérez", "Sánchez", "Martínez", "Castillo",
                 "Vargas", "Jiménez", "Núñez", "Herrera", "Morales", "Ortega", "Reyes",
                 "Cedeño", "Quintero", "Bethancourt"]
    ciudades = ["Panamá", "San Miguelito", "Colón", "David", "Santiago",
                "La Chorrera", "Chitré", "Arraiján"]
    registro = pd.to_datetime(rng.choice(pd.date_range("2020-01-01", "2024-12-31"), N_CLIENTES))
    clientes = pd.DataFrame({
        "ClienteID": [f"C{i:05d}" for i in range(1, N_CLIENTES + 1)],
        "Nombre": [f"{rng.choice(nombres)} {rng.choice(apellidos)}" for _ in range(N_CLIENTES)],
        "Genero": rng.choice(["F", "M"], N_CLIENTES, p=[0.55, 0.45]),
        "Edad": rng.integers(18, 70, N_CLIENTES).astype(float),
        "Ciudad": rng.choice(ciudades, N_CLIENTES, p=[0.45, 0.12, 0.08, 0.1, 0.06, 0.08, 0.06, 0.05]),
        "Segmento": rng.choice(["Nuevo", "Regular", "Frecuente", "VIP"], N_CLIENTES, p=[0.3, 0.4, 0.22, 0.08]),
        "FechaRegistro": registro.strftime("%Y-%m-%d"),
    })
    clientes.loc[rng.random(N_CLIENTES) < 0.03, "Edad"] = np.nan
    return clientes


def crear_inventario(rng, productos, tiendas, cal) -> pd.DataFrame:
    meses = sorted(cal["Fecha"].dt.strftime("%Y-%m").unique())
    fisicas = tiendas.loc[tiendas["Tipo"] == "Física", "TiendaID"]
    filas = []
    for t in fisicas:
        for p in productos["ProductoID"]:
            base = int(rng.integers(15, 120))
            for m in meses:
                quiebre = bool(rng.random() < 0.05)
                stock = 0 if quiebre else max(0, base + int(rng.integers(-20, 20)))
                filas.append((t, p, m, stock, quiebre))
    return pd.DataFrame(filas, columns=["TiendaID", "ProductoID", "AñoMes", "StockFinalMes", "QuiebreStock"])


def crear_ventas(rng, productos, clientes, tiendas, cal, inventario) -> pd.DataFrame:
    temp_por_fecha = cal.set_index("Fecha")["Temporada"]
    peso = cal["Temporada"].map(
        lambda t: 3.0 if t == "Navidad/Black Friday" else (1.8 if t != "Regular" else 1.0)
    ).to_numpy()
    peso = peso / peso.sum()
    sin_stock = set(map(tuple, inventario.loc[inventario["QuiebreStock"],
                                               ["TiendaID", "ProductoID", "AñoMes"]].to_numpy()))
    ids_tienda = tiendas["TiendaID"].to_numpy()
    p_tienda = [0.14, 0.16, 0.10, 0.09, 0.09, 0.06, 0.07, 0.06, 0.05, 0.18]
    medios = ["Tarjeta Crédito", "Tarjeta Débito", "Efectivo", "Yappy", "Transferencia"]
    desc_opciones = {
        "Navidad/Black Friday": ([0.10, 0.15, 0.20, 0.25, 0.30], [0.2, 0.25, 0.25, 0.2, 0.1]),
        "Regular": ([0.0, 0.05, 0.10], [0.75, 0.15, 0.10]),
        "Otra": ([0.0, 0.05, 0.10, 0.15], [0.4, 0.25, 0.2, 0.15]),
    }
    filas = []
    while len(filas) < N_VENTAS:
        fecha = cal["Fecha"].iloc[int(rng.choice(len(cal), p=peso))]
        tienda = str(rng.choice(ids_tienda, p=p_tienda))
        prod = productos.iloc[int(rng.integers(len(productos)))]
        if tienda != "T10" and (tienda, prod["ProductoID"], fecha.strftime("%Y-%m")) in sin_stock:
            continue
        temp = temp_por_fecha[fecha]
        clave = temp if temp in ("Navidad/Black Friday", "Regular") else "Otra"
        valores, probs = desc_opciones[clave]
        desc = float(rng.choice(valores, p=probs))
        cantidad = int(rng.choice([1, 2, 3, 4], p=[0.5, 0.2, 0.15, 0.15]))
        precio = float(prod["PrecioUnitario"])
        filas.append({
            "VentaID": f"V{len(filas) + 1:06d}",
            "Fecha": fecha.strftime("%Y-%m-%d"),
            "ClienteID": clientes["ClienteID"].iloc[int(rng.integers(len(clientes)))],
            "ProductoID": prod["ProductoID"],
            "TiendaID": tienda,
            "Cantidad": cantidad,
            "PrecioUnitario": precio,
            "DescuentoPct": desc,
            "Total": round(precio * cantidad * (1 - desc), 2),
            "MedioPago": str(rng.choice(medios)),
        })
    return pd.DataFrame(filas)


def crear_devoluciones(rng, ventas) -> pd.DataFrame:
    muestra = ventas.sample(frac=0.045, random_state=SEED)
    motivos = ["Producto defectuoso", "Talla incorrecta", "No cumplió expectativas",
               "Cambio de opinión", "Producto dañado en envío"]
    dias = rng.integers(1, 20, len(muestra))
    fechas = pd.to_datetime(muestra["Fecha"]).to_numpy() + pd.to_timedelta(dias, unit="D").to_numpy()
    return pd.DataFrame({
        "DevolucionID": [f"D{i:05d}" for i in range(1, len(muestra) + 1)],
        "VentaID": muestra["VentaID"].to_numpy(),
        "FechaDevolucion": pd.to_datetime(fechas).strftime("%Y-%m-%d"),
        "Motivo": rng.choice(motivos, len(muestra)),
        "CantidadDevuelta": muestra["Cantidad"].to_numpy(),
    })


def main(salida: Path) -> None:
    rng = np.random.default_rng(SEED)
    salida.mkdir(parents=True, exist_ok=True)
    cal = crear_calendario()
    tiendas = crear_tiendas()
    productos = crear_productos(rng)
    clientes = crear_clientes(rng)
    inventario = crear_inventario(rng, productos, tiendas, cal)
    ventas = crear_ventas(rng, productos, clientes, tiendas, cal, inventario)
    devoluciones = crear_devoluciones(rng, ventas)

    tablas = {
        "Fact_Ventas": ventas, "Fact_Devoluciones": devoluciones,
        "Fact_Inventario": inventario, "Dim_Producto": productos,
        "Dim_Cliente": clientes, "Dim_Tienda": tiendas, "Dim_Calendario": cal,
    }
    with pd.ExcelWriter(salida / "Retail_Dataset.xlsx", engine="openpyxl") as xlsx:
        for nombre, df in tablas.items():
            df.to_csv(salida / f"{nombre}.csv", index=False)
            df.to_excel(xlsx, sheet_name=nombre, index=False)
            print(f"{nombre}: {len(df):,} filas")


if __name__ == "__main__":
    main(Path(sys.argv[1] if len(sys.argv) > 1 else "data_generada"))
