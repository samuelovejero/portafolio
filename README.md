# Ignacio Samuel Ovejero Pirez · Portafolio

Analista con 3 años de experiencia en procesos administrativos, en Tucumán (Argentina). Transformo los datos del ERP en información para decidir: conciliaciones automáticas, tableros e informes, y consultas directas a la base de datos.

> **Sobre la confidencialidad:** estos proyectos los hice en mi trabajo, así que no publico código, datos ni capturas de la empresa. Acá cuento qué problema resolvía cada uno, cómo funciona y qué resultado tuvo. En una entrevista puedo explicar cada uno en detalle.
>
> **Sobre la IA:** el código lo desarrollé con Claude como asistente de programación. La lógica de cada proceso es mía; la IA me permitió llevarla más lejos.

---

## Proyectos

### 1. Conciliación automática de comprobantes (AFIP vs. ERP)
**Problema:** controlar a mano que cada comprobante de AFIP estuviera registrado en el ERP llevaba medio día.
**Cómo lo resolví:** primero lo armé yo solo en **Power Query (M)**, cruzando 7 fuentes (AFIP, facturas, notas de crédito y notas de débito del ERP), y el control pasó a resolverse al instante. Después lo escalé a **Python** con asistencia de IA: cruza por CUIT, tipo y número, asigna la información necesaria para su registro y se detiene si la base de origen viene mal.
**Resultado:** acompañó una baja del 25 % en los comprobantes pendientes en dos meses, junto con el trabajo del equipo.

### 2. Conexión directa al ERP por SQL
**Problema:** los informes dependían de exportaciones manuales del sistema.
**Cómo lo resolví:** consultas **SQL** de solo lectura y Python que leen la base del ERP directamente. Antes de reemplazar un proceso, valida los importes contra el método anterior y guarda un respaldo.
**Resultado:** reemplazó 4 exportaciones manuales; la lectura tarda segundos y la actualización completa, minutos.

### 3. Aplicación web e informe gerencial
**Problema:** la información del área estaba dispersa en planillas.
**Cómo lo resolví:** una aplicación web interna (Python, HTML/JavaScript, SQLite) con tablero, informe mensual interactivo, tareas, calendario y diagrama de Gantt. Incluye indicadores de cumplimiento, ritmo y concentración, con control de cierre de totales.
**Resultado:** documentada y empaquetada para que otra persona del equipo pueda generar el informe.

### 4. Seguimiento de remitos y cobranzas
**Problema:** no había una vista única del recorrido de un remito hasta su cobro.
**Cómo lo resolví:** vinculé las lecturas QR de los remitos con la factura y el cobro (SQL, pandas, Excel), con prioridades y un tablero.
**Resultado:** diagnóstico y propuestas presentados a Gerencia.

### 5. Costo de flete sobre ventas
**Cómo lo resolví:** extraigo los números de remito del texto de las facturas de transporte y los valorizo con SQL y Python.
**Resultado:** vinculé el 74 % de las facturas con sus remitos, la base para medir el costo de flete sobre las ventas.

### 6. Lectura automática de correos y comprobantes (OCR)
Un agente que lee los correos del área y sus adjuntos, incluso escaneados (OCR), reconoce los comprobantes, archiva los PDF y separa lo que hay que cargar de lo que hay que reclamar. Prepara los borradores de reclamo, pero no envía nada solo.

### 7. Circuito unificado de transportes
Propuesta presentada a Gerencia y una planilla única sincronizada con el ERP (Python, API de Google Sheets y SQL).

### Antes: proceso único de control de fletes (Uniber)
Lideré la implementación de un proceso único, digitalizado y centralizado, para controlar todos los tipos de flete (ventas, abastecimiento e internos) en 4 provincias.

---

## Power BI, DAX y Power Query
- **En curso:** [tablero de Compras y Cuentas a Pagar](tablero-compras/) en Power BI, con datos ficticios.
- **Power Query (M):** lo usé en el trabajo; la primera versión de la conciliación (proyecto 1) la hice con Power Query.
- **Power BI y DAX:** formación certificada en Data Analytics (UNC / MundoSE, 2026). En el trabajo armé tableros en Excel y Looker Studio. Sigo practicando DAX.

## Herramientas
Excel avanzado (tablas dinámicas, Power Query) · Power BI · Looker Studio · SQL · Python · SAP (TM/MM)

## Formación
- Licenciatura en Administración de Empresas, UTN (en curso)
- Técnico Superior en Administración de Empresas, Instituto I.C.E. (2023–2025)
- Data Analytics, UNC / MundoSE (2026)
