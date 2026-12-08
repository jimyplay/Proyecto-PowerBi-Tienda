# Dashboard de ventas retail en Power BI

Proyecto de portafolio de análisis de datos. Un reporte de Power BI de seis páginas sobre una cadena retail ficticia en Panamá, construido sobre un modelo estrella con medidas DAX.

> **Nota:** todos los datos son sintéticos. Se generaron para este proyecto y no corresponden a ninguna empresa real. Las conclusiones sirven para demostrar la técnica, no como hallazgos de negocio.

## Contenido del reporte

| # | Página | Qué responde |
|---|---|---|
| 1 | Resumen Ejecutivo | Ventas, margen, ticket promedio y crecimiento interanual; tendencia mensual y ventas por categoría |
| 2 | Temporada y Tienda | Ventas por día y descuento efectivo por temporada; ventas por tienda; canal físico frente a online |
| 3 | Rentabilidad | Margen real frente a margen ideal; margen perdido por descuentos; rentabilidad por subcategoría |
| 4 | Quiebres de Stock | Frecuencia de quiebres y ventas perdidas estimadas por tienda, categoría y producto |
| 5 | Devoluciones | Tasa de devolución por motivo, categoría, marca y mes |
| 6 | Segmentación RFM | Clasificación de clientes por recencia, frecuencia y valor monetario |

## Datos

Siete tablas en `data/`, disponibles en CSV y en un solo libro de Excel (`Retail_Dataset.xlsx`).

| Tabla | Tipo | Filas | Contenido |
|---|---|---|---|
| `Fact_Ventas` | Hechos | 18 000 | Transacciones de 2023 y 2024, con descuento y medio de pago |
| `Fact_Devoluciones` | Hechos | 810 | Devoluciones con motivo y cantidad |
| `Fact_Inventario` | Hechos | 19 872 | Stock mensual por tienda y producto, con indicador de quiebre |
| `Dim_Producto` | Dimensión | 92 | Categoría, subcategoría, marca, costo y precio |
| `Dim_Cliente` | Dimensión | 800 | Segmento, edad, ciudad y fecha de registro |
| `Dim_Tienda` | Dimensión | 10 | Nueve tiendas físicas y una tienda online |
| `Dim_Calendario` | Dimensión | 731 | Fechas con temporada (Navidad/Black Friday, San Valentín, etc.) |

Rasgos deliberados del dataset, para tener algo que analizar:

- Descuentos más altos en temporadas especiales.
- Quiebres de stock aleatorios que impiden ventas en ciertos meses.
- Cerca de un 3 % de edades vacías en `Dim_Cliente`, tratadas como "Sin dato" en la columna `RangoEdad`.

## Modelo de datos

Esquema en estrella: las dimensiones filtran a las tablas de hechos con relaciones de uno a muchos y filtro en una sola dirección.

- `Dim_Producto`, `Dim_Cliente`, `Dim_Tienda` y `Dim_Calendario` se relacionan con `Fact_Ventas`.
- `Fact_Devoluciones` se relaciona con `Fact_Ventas` por `VentaID`.
- `Fact_Inventario` se relaciona con `Dim_Tienda`, `Dim_Producto` y `Dim_Calendario`.
- `Dim_Calendario` está marcada como tabla de fechas.

## Medidas DAX

Todas las medidas viven en una tabla `_Medidas`. El código completo está en [`docs/medidas_dax.md`](docs/medidas_dax.md). Entre las más relevantes:

- **Rentabilidad:** `Margen`, `Margen %`, `Margen Ideal`, `Margen Perdido por Descuento`.
- **Tiempo:** `Ventas Año Anterior` y `Crecimiento YoY %` con inteligencia de tiempo.
- **Quiebres:** `Ventas Perdidas Est.`, que estima lo que cada tienda vendía en promedio de cada producto en los meses en que se quedó sin stock.
- **RFM:** columnas calculadas de recencia, frecuencia y monetario, puntuadas del 1 al 5 por percentiles y agrupadas en cinco segmentos.

## Algunas lecturas del reporte

Con los datos sintéticos generados:

- Navidad/Black Friday es la temporada con más ventas por día y también la de mayor descuento efectivo, cercano al 19 %.
- Ambos años muestran el mismo pico de ventas en diciembre.
- El canal físico suma alrededor del 81 % de las ventas y el online alrededor del 19 %; aun así, la tienda online es la que más vende individualmente.
- El margen global ronda el 52 % y la tasa de devolución el 4,5 %.

## Cómo abrirlo

1. Descarga o clona el repositorio.
2. Abre `Dashboard_Retail_Panama.pbix` con Power BI Desktop.
3. Si Power BI pide actualizar las fuentes, apunta la conexión a `data/Retail_Dataset.xlsx`.
4. El tema visual `theme/Tema_Retail.json` ya está aplicado al reporte. Para reutilizarlo en otro archivo: *View* → *Themes* → *Browse for themes*.

## Estructura del repositorio

```
.
├── Dashboard_Retail_Panama.pbix
├── data/          # CSV por tabla y libro de Excel
├── docs/          # Medidas DAX
└── theme/         # Tema de colores de Power BI
```

## Herramientas

Power BI Desktop (Power Query, modelado y DAX) y Python para generar el dataset sintético.
