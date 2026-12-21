# Tablero de Compras y Cuentas a Pagar (Power BI) · en construcción

Proyecto de práctica con **datos ficticios**: un tablero como el que usaría un analista de control de gestión en un área de compras.

- **Power Query (M):** importación con configuración regional argentina, normalización de nombres de proveedores y eliminación de facturas duplicadas.
- **Modelo estrella:** proveedores y calendario como dimensiones; órdenes de compra, facturas y pagos como hechos.
- **DAX:** variación mensual, acumulado del año, Pareto de proveedores, cumplimiento de entregas, aging de deuda y plazo promedio de pago.

Los datos los genera `generar_datos.py` (empresas, importes y fechas inventados). El paso a paso está en [GUIA.md](GUIA.md).
