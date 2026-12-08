# Medidas DAX

Tabla de medidas: `_Medidas`. Las columnas calculadas de RFM están en `Dim_Cliente`.

## Ventas y rentabilidad

```dax
Ventas Totales = SUM(Fact_Ventas[Total])
```
```dax
Unidades Vendidas = SUM(Fact_Ventas[Cantidad])
```
```dax
Num Transacciones = COUNTROWS(Fact_Ventas)
```
```dax
Ticket Promedio = DIVIDE([Ventas Totales], [Num Transacciones])
```
```dax
Costo Total =
SUMX(
    Fact_Ventas,
    Fact_Ventas[Cantidad] * RELATED(Dim_Producto[CostoUnitario])
)
```
```dax
Margen = [Ventas Totales] - [Costo Total]
```
```dax
Margen % = DIVIDE([Margen], [Ventas Totales])
```
```dax
Ventas Brutas =
SUMX(
    Fact_Ventas,
    Fact_Ventas[Cantidad] * Fact_Ventas[PrecioUnitario]
)
```
```dax
% Descuento Efectivo = DIVIDE([Ventas Brutas] - [Ventas Totales], [Ventas Brutas])
```
```dax
Margen Ideal = [Ventas Brutas] - [Costo Total]
```
```dax
Margen % Ideal = DIVIDE([Margen Ideal], [Ventas Brutas])
```
```dax
Margen Perdido por Descuento = [Ventas Brutas] - [Ventas Totales]
```
```dax
Ventas por Día = DIVIDE([Ventas Totales], DISTINCTCOUNT(Dim_Calendario[Fecha]))
```

## Inteligencia de tiempo

```dax
Ventas Año Anterior = CALCULATE([Ventas Totales], SAMEPERIODLASTYEAR(Dim_Calendario[Fecha]))
```
```dax
Crecimiento YoY % =
VAR _a = MAX(Dim_Calendario[Año])
VAR _act = CALCULATE([Ventas Totales], Dim_Calendario[Año] = _a)
VAR _ant = CALCULATE([Ventas Totales], Dim_Calendario[Año] = _a - 1)
RETURN DIVIDE(_act - _ant, _ant)
```

## Quiebres de stock

```dax
Quiebres de Stock =
CALCULATE(COUNTROWS(Fact_Inventario), Fact_Inventario[QuiebreStock] = TRUE())
```
```dax
% Quiebre = DIVIDE([Quiebres de Stock], COUNTROWS(Fact_Inventario))
```
```dax
Ventas Perdidas Est. =
SUMX(
    FILTER(Fact_Inventario, Fact_Inventario[QuiebreStock] = TRUE()),
    VAR _t = Fact_Inventario[TiendaID]
    VAR _p = Fact_Inventario[ProductoID]
    VAR _meses = CALCULATE(DISTINCTCOUNT(Fact_Inventario[AñoMes]), ALL(Fact_Inventario))
    VAR _ventasPar =
        CALCULATE(
            [Ventas Totales],
            ALL(Dim_Calendario),
            Dim_Tienda[TiendaID] = _t,
            Dim_Producto[ProductoID] = _p
        )
    RETURN DIVIDE(_ventasPar, _meses)
)
```

Supuesto: es una estimación conservadora. Por cada mes con quiebre, se toma el promedio mensual histórico de esa tienda y ese producto, que incluye los propios meses sin stock.

## Devoluciones

```dax
Devoluciones = COUNTROWS(Fact_Devoluciones)
```
```dax
Unidades Devueltas = SUM(Fact_Devoluciones[CantidadDevuelta])
```
```dax
Tasa de Devolución = DIVIDE(COUNTROWS(Fact_Devoluciones), COUNTROWS(Fact_Ventas))
```
```dax
Valor Devuelto =
SUMX(
    Fact_Devoluciones,
    Fact_Devoluciones[CantidadDevuelta]
        * RELATED(Fact_Ventas[PrecioUnitario])
        * (1 - RELATED(Fact_Ventas[DescuentoPct]))
)
```
```dax
% Valor Devuelto = DIVIDE([Valor Devuelto], [Ventas Totales])
```

Supuesto: el filtro de fecha usa la fecha de la venta, no la de la devolución, de modo que la tasa mide qué porcentaje de lo vendido en un periodo terminó devuelto.

## Clientes

```dax
Clientes = DISTINCTCOUNT(Dim_Cliente[ClienteID])
```
```dax
Gasto por Cliente = DIVIDE([Ventas Totales], [Clientes])
```

## Segmentación RFM (columnas calculadas en `Dim_Cliente`)

```dax
Recencia =
VAR _ult = CALCULATE(MAX(Fact_Ventas[Fecha]))
VAR _ref = CALCULATE(MAX(Fact_Ventas[Fecha]), ALL(Fact_Ventas))
RETURN IF(ISBLANK(_ult), BLANK(), DATEDIFF(_ult, _ref, DAY))
```
```dax
Frecuencia = CALCULATE(COUNTROWS(Fact_Ventas))
```
```dax
Monetario = CALCULATE(SUM(Fact_Ventas[Total]))
```
```dax
R Score =
VAR _x = Dim_Cliente[Recencia]
RETURN
SWITCH(TRUE(),
    ISBLANK(_x), BLANK(),
    _x <= PERCENTILE.INC(Dim_Cliente[Recencia], 0.2), 5,
    _x <= PERCENTILE.INC(Dim_Cliente[Recencia], 0.4), 4,
    _x <= PERCENTILE.INC(Dim_Cliente[Recencia], 0.6), 3,
    _x <= PERCENTILE.INC(Dim_Cliente[Recencia], 0.8), 2,
    1)
```
```dax
F Score =
VAR _x = Dim_Cliente[Frecuencia]
RETURN
SWITCH(TRUE(),
    ISBLANK(_x), BLANK(),
    _x >= PERCENTILE.INC(Dim_Cliente[Frecuencia], 0.8), 5,
    _x >= PERCENTILE.INC(Dim_Cliente[Frecuencia], 0.6), 4,
    _x >= PERCENTILE.INC(Dim_Cliente[Frecuencia], 0.4), 3,
    _x >= PERCENTILE.INC(Dim_Cliente[Frecuencia], 0.2), 2,
    1)
```
```dax
M Score =
VAR _x = Dim_Cliente[Monetario]
RETURN
SWITCH(TRUE(),
    ISBLANK(_x), BLANK(),
    _x >= PERCENTILE.INC(Dim_Cliente[Monetario], 0.8), 5,
    _x >= PERCENTILE.INC(Dim_Cliente[Monetario], 0.6), 4,
    _x >= PERCENTILE.INC(Dim_Cliente[Monetario], 0.4), 3,
    _x >= PERCENTILE.INC(Dim_Cliente[Monetario], 0.2), 2,
    1)
```
```dax
Segmento RFM =
VAR _r = Dim_Cliente[R Score]
VAR _f = Dim_Cliente[F Score]
RETURN
SWITCH(TRUE(),
    ISBLANK(_r), "Sin compras",
    _r >= 4 && _f >= 4, "Campeones",
    _r >= 3 && _f >= 3, "Leales",
    _r <= 2 && _f >= 3, "En riesgo",
    _r <= 2 && _f <= 2, "Perdidos",
    "Ocasionales")
```

Las columnas RFM se calculan una sola vez sobre todo el histórico, por lo que no responden al filtro de año.

## Columnas auxiliares

```dax
AñoMes = FORMAT(Dim_Calendario[Fecha], "yyyy-mm")
```

En Power Query, `Dim_Cliente[RangoEdad]` agrupa la edad en rangos y marca como "Sin dato" los valores vacíos.
