# Retail Analytics Dashboard · Power BI

![Power BI](https://img.shields.io/badge/Power_BI-F2C811?style=flat&logo=powerbi&logoColor=black)
![DAX](https://img.shields.io/badge/DAX-1F4E79?style=flat)
![Power Query](https://img.shields.io/badge/Power_Query-2E86C1?style=flat)
![Python](https://img.shields.io/badge/Python-3776AB?style=flat&logo=python&logoColor=white)
![Excel](https://img.shields.io/badge/Excel-217346?style=flat&logo=microsoftexcel&logoColor=white)

**¿Dónde se escapa el margen de una cadena retail y qué clientes están dejando de comprar?** Este reporte de seis páginas responde esa pregunta con 18 000 transacciones, un modelo en estrella y más de 25 medidas y columnas calculadas en DAX.

## Vista previa

| | |
|---|---|
| ![Resumen ejecutivo](docs/img/01_resumen_ejecutivo.png) | ![Temporada y tienda](docs/img/02_temporada_tienda.png) |
| **Resumen ejecutivo**: ventas, ticket, margen y crecimiento | **Temporada y tienda**: picos de campaña, tiendas y canal |
| ![Rentabilidad](docs/img/03_rentabilidad.png) | ![Quiebres de stock](docs/img/04_quiebres_stock.png) |
| **Rentabilidad**: margen real vs. ideal y pérdida por descuentos | **Quiebres de stock**: ventas perdidas por producto y tienda |
| ![Devoluciones](docs/img/05_devoluciones.png) | ![Segmentación RFM](docs/img/06_segmentacion_rfm.png) |
| **Devoluciones**: tasa por marca, categoría y motivo | **Segmentación RFM**: clientes por recencia, frecuencia y gasto |

> Las capturas son del reporte interactivo (`.pbix`) y algunas muestran un filtro activo, por ejemplo una región o un segmento.

## Preguntas que responde

| Pregunta de negocio | Página |
|---|---|
| ¿Cómo van las ventas, el margen y el crecimiento frente al año anterior? | Resumen Ejecutivo |
| ¿Cuánto cuesta vender en Navidad y en Black Friday? ¿Qué tiendas y qué canal rinden más? | Temporada y Tienda |
| ¿Cuánto margen se pierde por descuentos, y en qué categorías? | Rentabilidad |
| ¿Cuánto se deja de vender cuando se agota el stock? | Quiebres de Stock |
| ¿Por qué devuelven los clientes y qué marcas fallan más? | Devoluciones |
| ¿Quiénes son los clientes campeones y quiénes están en riesgo de irse? | Segmentación RFM |

## Lo que encontré

Con los datos sintéticos del proyecto:

- **Navidad y Black Friday** son la temporada con más ventas por día y también la de mayor descuento efectivo, cercano al **19 %**.
- Las ventas crecieron un **2,7 %** de 2023 a 2024 (de 768 K a 789 K); el negocio es muy estacional y ambos años repiten el mismo **pico de diciembre**.
- El canal físico concentra alrededor del **81 %** de las ventas; aun así, la **tienda online es la que más vende individualmente**.
- El margen global es del **52,5 %**; los descuentos le restan unos **102 K** (cerca del 6,6 % de las ventas).
- La tasa de quiebre de stock es de casi el **5 %** y deja unos **63 K** de ventas perdidas estimadas; Ropa y Belleza son las categorías más afectadas.
- La tasa de devolución global es del **4,5 %**, con diferencias importantes por marca y por categoría.

## Qué demuestra este proyecto

| Habilidad | Dónde se ve |
|---|---|
| Modelado dimensional | Esquema en estrella con 3 tablas de hechos y 4 dimensiones |
| DAX avanzado | `CALCULATE`, `SUMX`, `SAMEPERIODLASTYEAR`, variables, columnas calculadas con percentiles |
| Inteligencia de tiempo | Comparación con el año anterior y tabla de fechas con temporadas |
| Análisis de negocio | Margen ideal frente a margen real, y ventas perdidas por quiebre de stock |
| Segmentación de clientes | RFM con puntuación del 1 al 5 y cinco segmentos |
| Calidad de datos | Nulos tratados y documentados (`Sin dato`), tipos corregidos en Power Query |
| Diseño de reportes | Tema propio, plantilla común a las seis páginas y segmentadores sincronizados |
| Generación de datos | Script en Python para crear el dataset sintético |

## Modelo de datos

```
 Dim_Calendario    Dim_Cliente    Dim_Producto    Dim_Tienda
        │               │               │              │
        └───────────────┴───────┬───────┴──────────────┤
                                ▼                      │
                          Fact_Ventas                  │
                                │                      │
                                ▼                      ▼
                        Fact_Devoluciones        Fact_Inventario
```

Relaciones de uno a muchos con filtro en una sola dirección. `Dim_Calendario` está marcada como tabla de fechas, y `Fact_Inventario` se conecta con `Dim_Tienda` y `Dim_Producto`.

| Tabla | Tipo | Filas |
|---|---|---|
| `Fact_Ventas` | Hechos | 18 000 |
| `Fact_Inventario` | Hechos | 19 872 |
| `Fact_Devoluciones` | Hechos | 810 |
| `Dim_Producto` | Dimensión | 92 |
| `Dim_Cliente` | Dimensión | 800 |
| `Dim_Tienda` | Dimensión | 10 |
| `Dim_Calendario` | Dimensión | 731 |

## Medidas DAX destacadas

El código completo está en [`docs/medidas_dax.md`](docs/medidas_dax.md).

- **Margen perdido por descuento:** diferencia entre las ventas a precio de lista y las ventas reales.
- **Crecimiento YoY %:** compara siempre el último año contra el anterior, también cuando no hay filtro.
- **Ventas perdidas estimadas:** por cada mes con quiebre, toma el promedio mensual histórico de esa tienda y ese producto. Es una estimación conservadora y así se declara.
- **RFM:** recencia, frecuencia y monetario puntuados por percentiles y agrupados en Campeones, Leales, Ocasionales, En riesgo y Perdidos.

## Cómo abrirlo

1. Descarga o clona el repositorio.
2. Abre `Dashboard_Retail_Panama.pbix` con Power BI Desktop.
3. Si Power BI pide actualizar las fuentes, apunta la conexión a `data/Retail_Dataset.xlsx`.
4. El tema `theme/Tema_Retail.json` ya está aplicado. Para reutilizarlo: *View* → *Themes* → *Browse for themes*.

## Estructura del repositorio

```
.
├── Dashboard_Retail_Panama.pbix   # el reporte
├── data/                          # datasets en CSV y Excel
├── assets/fondo_vangogh.png       # fondo de las páginas del reporte
├── docs/
│   ├── medidas_dax.md             # todas las medidas DAX documentadas
│   └── img/                       # capturas de las seis páginas
├── scripts/
│   ├── generar_dataset.py         # generador del dataset sintético
│   └── generar_fondo.py           # generador del fondo de pinceladas
└── theme/Tema_Retail.json         # tema de colores
```

## Sobre los datos

Los datos son **sintéticos**: no corresponden a ninguna empresa real. Se generaron con reglas deliberadas (descuentos altos en temporadas especiales, quiebres de stock aleatorios, nulos en edad) para tener algo realista que analizar. El script `scripts/generar_dataset.py` es una versión de referencia del generador: al ejecutarlo produce datos con la misma estructura, pero no idénticos a los CSV incluidos, que son los que carga el reporte.

## Autor

**Jeremy Martínez** · Estudiante de Ingeniería de Software · Panamá · [GitHub](https://github.com/jimyplay)
