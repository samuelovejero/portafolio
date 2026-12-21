# Guía: tablero de Compras y Cuentas a Pagar en Power BI

Vas a construir, paso a paso, un tablero como el que usaría un analista de control de gestión en un área de compras: cuánto se compra, a quién, si los proveedores cumplen y cuánto se debe.

- **Datos:** ficticios, generados con `generar_datos.py`. Imitan una exportación de un ERP argentino, con errores de carga a propósito para practicar Power Query.
- **Tiempo:** de 4 a 6 horas, en 3 o 4 sesiones. Hazlo por partes y marca cada casilla.
- **Necesitas:** Power BI Desktop (gratis, para Windows) y esta guía abierta al lado.
- **Regla de oro:** después de cada medida, compara tu resultado con la tabla de control (sección 7). Si no te da igual, el error está antes, no después.

---

## 1. Descargar los datos
- [ ] Entra a https://github.com/samuelovejero/portafolio, toca **Code → Download ZIP** y descomprímelo.
- [ ] Los 4 archivos están en `tablero-compras/datos/`:

| Archivo | Qué es | Filas |
|---|---|---|
| `proveedores.csv` | 36 proveedores, con rubro, provincia y plazo de pago | 36 |
| `ordenes_compra.csv` | Órdenes de compra de enero a noviembre de 2026 | 1.400 |
| `facturas.csv` | Facturas de proveedores (¡trae 3 duplicadas!) | 1.357 |
| `pagos.csv` | Órdenes de pago | 1.115 |

**Fecha de corte de los datos: 30/11/2026.** Todo lo "vencido" se mide a esa fecha.

---

## 2. Power Query: importar y limpiar (lenguaje M)
En Power BI: **Inicio → Obtener datos → Texto/CSV**, y para cada archivo toca **Transformar datos** (no "Cargar").

### 2.1 Configuración de cada CSV
- [ ] **Origen del archivo:** `65001: Unicode (UTF-8)`. Si ves "TucumÃ¡n", está mal.
- [ ] **Delimitador:** punto y coma.
- [ ] Revisa que la primera fila sean los encabezados (**Usar la primera fila como encabezado**).

### 2.2 Tipos de dato con configuración regional (el error más común)
Los importes vienen con coma decimal (`122237,15`) y las fechas como `21/01/2026`. Si tu Windows está en inglés, Power BI los lee mal.
- [ ] Selecciona cada columna de fecha → clic derecho → **Cambiar tipo → Usar configuración regional** → Tipo: **Fecha** · Configuración regional: **Español (Argentina)**.
- [ ] Lo mismo con cada `importe` → Tipo: **Número decimal** · **Español (Argentina)**.
- [ ] `plazo_pago_dias` → **Número entero**.

Mira la barra de fórmulas: Power Query escribió M por ti. Debería verse así:
```m
= Table.TransformColumnTypes(#"Encabezados promovidos", {{"importe", type number}}, "es-AR")
```

### 2.3 Limpiar `proveedores`
Hay 2 proveedores cargados en MAYÚSCULAS y con espacios de más.
- [ ] Columna `proveedor` → **Transformar → Formato → Recortar** (saca los espacios).
- [ ] **Formato → Poner En Mayúsculas Cada Palabra**. Ojo: "S.A." queda "S.a.".
- [ ] Arréglalo con **Reemplazar valores**: `S.a.` → `S.A.` y `S.r.l.` → `S.R.L.`.

> **Para la entrevista:** "Normalicé los nombres de proveedores en Power Query: recorte, formato y reemplazos."

### 2.4 Limpiar `facturas`
- [ ] Selecciona `id_factura` → **Inicio → Quitar filas → Quitar duplicados**. De 1.357 filas tienen que quedar **1.354**.
- Si no lo haces, en el paso 4 Power BI no te va a dejar crear la relación con `pagos`, porque `id_factura` tiene que ser único.

### 2.5 Cerrar y aplicar
- [ ] **Inicio → Cerrar y aplicar**.

---

## 3. Tabla Calendario (DAX)
Toda tabla de fechas que use inteligencia de tiempo (mes anterior, acumulado del año) necesita un calendario propio.
- [ ] **Modelado → Nueva tabla** y pega:
```dax
Calendario =
ADDCOLUMNS (
    CALENDAR ( DATE ( 2026, 1, 1 ), DATE ( 2026, 12, 31 ) ),
    "Año", YEAR ( [Date] ),
    "Mes", FORMAT ( [Date], "mmm" ),
    "Mes Nro", MONTH ( [Date] )
)
```
- [ ] Selecciona la columna `Mes` → **Herramientas de columnas → Ordenar por columna → Mes Nro** (si no, los meses salen en orden alfabético).
- [ ] Selecciona la tabla → **Marcar como tabla de fechas** → columna `Date`.

---

## 4. Modelo: las relaciones
Ve a la **Vista de modelo** (el ícono de las tablas unidas, a la izquierda) y arrastra para crear:

| Desde (lado 1) | Hacia (lado muchos) |
|---|---|
| `proveedores[id_proveedor]` | `ordenes_compra[id_proveedor]` |
| `proveedores[id_proveedor]` | `facturas[id_proveedor]` |
| `facturas[id_factura]` | `pagos[id_factura]` |
| `Calendario[Date]` | `ordenes_compra[fecha_oc]` |
| `Calendario[Date]` | `facturas[fecha_factura]` |

- [ ] Todas de **uno a varios**, con dirección de filtro **única**.
- [ ] No relaciones `ordenes_compra` con `facturas`: crearías dos caminos entre las mismas tablas y Power BI marcaría una relación como inactiva.

> **Para la entrevista:** esto es un **modelo estrella**: las dimensiones (proveedores, calendario) filtran a las tablas de hechos (órdenes, facturas, pagos).

---

## 5. Columnas calculadas en `facturas` (DAX)
Una **columna** se calcula fila por fila y se guarda; una **medida** se calcula al momento según los filtros. El estado de cada factura es una propiedad de la fila, así que va como columna.

- [ ] En la tabla `facturas` → **Nueva columna**, una por vez:
```dax
Pagada = NOT ISEMPTY ( RELATEDTABLE ( pagos ) )
```
```dax
Dias vencida =
IF (
    NOT facturas[Pagada],
    DATEDIFF ( facturas[fecha_vencimiento], DATE ( 2026, 11, 30 ), DAY )
)
```
```dax
Tramo =
SWITCH (
    TRUE (),
    facturas[Pagada], "Pagada",
    facturas[Dias vencida] <= 0, "A vencer",
    facturas[Dias vencida] <= 30, "1-30 días",
    facturas[Dias vencida] <= 60, "31-60 días",
    facturas[Dias vencida] <= 90, "61-90 días",
    "Más de 90 días"
)
```
Esto es un **aging de deuda** (antigüedad de saldos), lo que cualquier área de cuentas a pagar mira todas las semanas.

---

## 6. Medidas (DAX)
Crea una tabla vacía para ordenarlas: **Inicio → Especificar datos** → nómbrala `Medidas` → Cargar. Después crea cada medida con clic derecho en `Medidas` → **Nueva medida**.

### 6.1 Compras
```dax
Compras =
CALCULATE ( SUM ( ordenes_compra[importe] ), ordenes_compra[estado] <> "Anulada" )
```
`CALCULATE` cambia el contexto de filtro: acá suma solo las órdenes no anuladas.
```dax
Cantidad OC = COUNTROWS ( ordenes_compra )
```
```dax
Compras mes anterior =
CALCULATE ( [Compras], DATEADD ( Calendario[Date], -1, MONTH ) )
```
```dax
Var % mensual =
DIVIDE ( [Compras] - [Compras mes anterior], [Compras mes anterior] )
```
```dax
Compras acumuladas = TOTALYTD ( [Compras], Calendario[Date] )
```
`DIVIDE` evita el error de dividir por cero; `DATEADD` y `TOTALYTD` funcionan gracias a la tabla Calendario.

### 6.2 Cumplimiento de proveedores
```dax
OC recibidas =
CALCULATE ( [Cantidad OC], ordenes_compra[estado] = "Recibida" )
```
```dax
Entregas a tiempo =
COUNTROWS (
    FILTER (
        ordenes_compra,
        ordenes_compra[estado] = "Recibida"
            && ordenes_compra[fecha_entrega_real] <= ordenes_compra[fecha_entrega_pactada]
    )
)
```
```dax
% Entregas a tiempo = DIVIDE ( [Entregas a tiempo], [OC recibidas] )
```
`FILTER` recorre la tabla fila por fila: sirve cuando la condición compara dos columnas entre sí.

### 6.3 Concentración de proveedores
```dax
Ranking proveedor =
RANKX ( ALL ( proveedores[proveedor] ), [Compras] )
```
```dax
% Top 10 proveedores =
DIVIDE (
    CALCULATE ( [Compras], TOPN ( 10, ALL ( proveedores[proveedor] ), [Compras] ) ),
    CALCULATE ( [Compras], ALL ( proveedores ) )
)
```
```dax
% Acumulado (Pareto) =
VAR ComprasActual = [Compras]
VAR Tabla =
    ADDCOLUMNS ( ALL ( proveedores[proveedor] ), "@Compras", [Compras] )
VAR Acumulado =
    SUMX ( FILTER ( Tabla, [@Compras] >= ComprasActual ), [@Compras] )
RETURN
    DIVIDE ( Acumulado, CALCULATE ( [Compras], ALL ( proveedores ) ) )
```
`ALL` saca los filtros (para comparar contra el total) y `VAR` guarda resultados intermedios: la medida es más clara y más rápida.

### 6.4 Cuentas a pagar
```dax
Facturado = SUM ( facturas[importe] )
```
```dax
Pagado = SUM ( pagos[importe] )
```
```dax
Saldo pendiente = [Facturado] - [Pagado]
```
```dax
Deuda vencida =
CALCULATE ( [Facturado], facturas[Pagada] = FALSE (), facturas[Dias vencida] > 0 )
```
```dax
Plazo promedio de pago (días) =
AVERAGEX (
    pagos,
    DATEDIFF ( RELATED ( facturas[fecha_factura] ), pagos[fecha_pago], DAY )
)
```
```dax
% Pagos fuera de término =
DIVIDE (
    COUNTROWS ( FILTER ( pagos, pagos[fecha_pago] > RELATED ( facturas[fecha_vencimiento] ) ) ),
    COUNTROWS ( pagos )
)
```
`RELATED` trae un dato del lado "uno" de la relación (la factura) a cada fila del lado "muchos" (el pago).

- [ ] Dale formato a cada medida (**Herramientas de medidas**): moneda en pesos sin decimales para los importes, porcentaje con 1 decimal para los %.

---

## 7. Tabla de control: lo que te tiene que dar
Pon cada medida en una **Tarjeta**, sin ningún filtro aplicado:

| Medida | Resultado esperado |
|---|---|
| Compras | $ 2.444.005.302 |
| Cantidad OC | 1.400 (1.365 recibidas · 33 pendientes · 2 anuladas) |
| % Entregas a tiempo | 85,9 % |
| % Top 10 proveedores | 78,3 % |
| Proveedor n.º 1 | Insumos Cruz Alta S.A. · $ 474.027.613 |
| Compras de noviembre | $ 212.863.518 |
| Var % mensual (noviembre) | 2,3 % |
| Facturado | $ 2.336.052.677 |
| Pagado | $ 1.938.791.490 |
| Saldo pendiente | $ 397.261.187 |
| Deuda vencida | $ 103.558.034 |
| Plazo promedio de pago | 46,5 días |
| % Pagos fuera de término | 30,0 % |

**Aging (saldo por tramo):** A vencer $ 293.703.153 · 1-30 días $ 27.395.443 · 31-60 días $ 11.935.010 · 61-90 días $ 17.089.403 · Más de 90 días $ 47.138.178.

Si **Facturado** te da más, no quitaste las facturas duplicadas (paso 2.4).

---

## 8. Las 3 páginas del tablero
Colores sugeridos (los mismos de tu CV): azul `#1F3A5F`, celeste `#3A7CA5`, gris `#666666`. Se cargan en **Vista → Temas → Personalizar el tema actual**.

### Página 1 · Resumen
- **Tarjetas** arriba: Compras, Cantidad OC, % Entregas a tiempo, Saldo pendiente, Deuda vencida.
- **Gráfico de columnas:** Compras por `Calendario[Mes]`, con la línea de Compras acumuladas (gráfico combinado de líneas y columnas).
- **Gráfico de anillos:** Compras por `proveedores[rubro]`.
- **Segmentaciones** (filtros): Mes, Rubro y Provincia.

### Página 2 · Proveedores
- **Tabla:** proveedor, rubro, Compras, Ranking proveedor, % Entregas a tiempo, % Acumulado (Pareto), ordenada por Compras.
- **Gráfico de Pareto:** columnas con Compras por proveedor y línea con % Acumulado (gráfico combinado). Agrega una línea constante en 80 %.
- **Formato condicional** en % Entregas a tiempo: rojo si es menor a 80 %.
- **Tarjeta:** % Top 10 proveedores.

### Página 3 · Cuentas a pagar
- **Gráfico de barras:** Saldo por `facturas[Tramo]` (filtra "Pagada" afuera). Ordénalo de "A vencer" a "Más de 90 días".
- **Tabla de vencidas:** proveedor, id_factura, fecha_vencimiento, Dias vencida, importe, filtrada por Dias vencida > 0 y ordenada de mayor a menor.
- **Tarjetas:** Plazo promedio de pago y % Pagos fuera de término.

- [ ] En cada página, un título y una línea de texto que diga qué conclusión sacas. Por ejemplo: "10 proveedores concentran el 78 % de las compras".

---

## 9. Subirlo a tu portafolio
- [ ] Guarda el archivo como `tablero-compras.pbix`.
- [ ] Saca una captura de cada página (**Archivo → Exportar → PDF**, o la herramienta Recortes de Windows) y guárdalas como `captura-1-resumen.png`, `captura-2-proveedores.png`, `captura-3-cuentas-a-pagar.png`.
- [ ] Mándale a Claude las capturas y el `.pbix`, o súbelos tú en GitHub: entra a la carpeta `tablero-compras` → **Add file → Upload files**.
- Claude actualiza el README del portafolio con las capturas y lo que aprendiste.

## 10. Cómo contarlo en una entrevista
> "Armé un tablero de compras y cuentas a pagar en Power BI con datos ficticios que imitan un ERP. Limpié los datos en Power Query (configuración regional, nombres de proveedores, facturas duplicadas), armé un modelo estrella con calendario y escribí medidas en DAX: variación mensual, acumulado del año, Pareto de proveedores, cumplimiento de entregas y aging de deuda. Todo validado contra totales de control."

Si te preguntan algo de DAX que no sabes, di la verdad: "eso todavía no lo usé, pero lo resolvería así…" y explica tu razonamiento.
