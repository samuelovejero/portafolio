"""Genera los datos ficticios del tablero de Compras y Cuentas a Pagar.

Todo es inventado: empresas, importes y fechas. Los archivos imitan una exportación real de un ERP
argentino (separador ";", coma decimal, fechas dd/mm/aaaa y algunos errores de carga a propósito),
para practicar la limpieza en Power Query.

Uso: python3 generar_datos.py   (escribe los CSV en la carpeta datos/)
"""
import csv
import random
from datetime import date, timedelta
from pathlib import Path

random.seed(2026)
SALIDA = Path(__file__).parent / "datos"
INICIO, CORTE = date(2026, 1, 1), date(2026, 11, 30)

RUBROS = {
    "Materia prima": (900_000, 6_000_000),
    "Embalaje": (150_000, 1_200_000),
    "Transporte": (200_000, 1_800_000),
    "Mantenimiento": (80_000, 900_000),
    "Servicios": (50_000, 600_000),
}
NOMBRES = ["Andina", "Del Norte", "Aconquija", "San Javier", "Calchaquí", "Lules", "El Cadillal", "Tafí",
           "Famaillá", "Los Valles", "Río Salí", "La Cocha", "Simoca", "Monteros", "Trancas", "Raco",
           "Yerba Buena", "El Mollar", "Amaicha", "Concepción", "Aguilares", "Alderetes", "Banda", "Leales",
           "Graneros", "Burruyacú", "Chicligasta", "Cruz Alta", "Tapia", "Ticucho", "Medinas", "Colalao",
           "Ampimpa", "Anfama", "Siambón", "Choromoro"]
TIPOS = {"Materia prima": "Insumos", "Embalaje": "Envases", "Transporte": "Logística",
         "Mantenimiento": "Servicios Técnicos", "Servicios": "Soluciones"}
PROVINCIAS = ["Tucumán"] * 6 + ["Salta", "Jujuy", "Catamarca", "Santiago del Estero", "Buenos Aires", "Córdoba"]


def fmt_fecha(d):
    return d.strftime("%d/%m/%Y") if d else ""


def fmt_importe(x):
    return f"{x:.2f}".replace(".", ",")


def escribir(nombre, encabezado, filas):
    with (SALIDA / nombre).open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(encabezado)
        w.writerows(filas)


def main():
    SALIDA.mkdir(exist_ok=True)
    # Proveedores: pocos concentran mucho (como en la realidad)
    proveedores = []
    for i, base in enumerate(NOMBRES, 1):
        rubro = random.choices(list(RUBROS), weights=[30, 20, 20, 15, 15])[0]
        nombre = f"{TIPOS[rubro]} {base} S.A." if i % 3 else f"{TIPOS[rubro]} {base} S.R.L."
        cumplimiento = random.uniform(0.65, 0.98)        # probabilidad de entregar a tiempo
        peso = random.paretovariate(1.2)                  # para la concentración de compras
        proveedores.append({"id": f"PRV{i:03d}", "nombre": nombre, "rubro": rubro,
                            "provincia": random.choice(PROVINCIAS), "plazo": random.choice([30, 30, 45, 60]),
                            "cumple": cumplimiento, "peso": peso})

    filas_prov = []
    for p in proveedores:
        nombre = p["nombre"]
        if p["id"] in ("PRV007", "PRV019"):
            nombre = "  " + nombre.upper() + " "           # error de carga: mayúsculas y espacios
        filas_prov.append([p["id"], nombre, p["rubro"], p["provincia"], p["plazo"]])
    escribir("proveedores.csv", ["id_proveedor", "proveedor", "rubro", "provincia", "plazo_pago_dias"], filas_prov)

    ocs, facturas, pagos = [], [], []
    pesos = [p["peso"] for p in proveedores]
    n_fac = n_pago = 0
    for n in range(1, 1401):
        p = random.choices(proveedores, weights=pesos)[0]
        f_oc = INICIO + timedelta(days=random.randint(0, (CORTE - INICIO).days - 5))
        lo, hi = RUBROS[p["rubro"]]
        importe = round(random.uniform(lo, hi) * (1 + (f_oc.month - 1) * 0.025), 2)  # inflación mensual
        pactada = f_oc + timedelta(days=random.choice([7, 10, 15, 20]))
        if pactada > CORTE and random.random() < 0.7:
            real = None                                   # todavía no entregada
        elif random.random() < p["cumple"]:
            real = pactada - timedelta(days=random.randint(0, 3))
        else:
            real = pactada + timedelta(days=random.randint(1, 25))
        if real and real > CORTE:
            real = None
        estado = "Recibida" if real else ("Anulada" if random.random() < 0.04 else "Pendiente")
        if estado == "Anulada":
            real = None
        id_oc = f"OC-{n:05d}"
        ocs.append([id_oc, fmt_fecha(f_oc), p["id"], p["rubro"], fmt_importe(importe),
                    fmt_fecha(pactada), fmt_fecha(real), estado])

        if estado != "Recibida":
            continue
        n_fac += 1
        f_fac = real + timedelta(days=random.randint(0, 6))
        if f_fac > CORTE:
            continue
        venc = f_fac + timedelta(days=p["plazo"])
        imp_fac = round(importe * random.choice([1, 1, 1, 1, 0.98, 1.01]), 2)   # diferencias de precio
        id_fac = f"FC-A-{n_fac:06d}"
        facturas.append([id_fac, id_oc, p["id"], fmt_fecha(f_fac), fmt_fecha(venc), fmt_importe(imp_fac)])
        if n_fac in (37, 412, 873):
            facturas.append(facturas[-1][:])               # error de carga: factura duplicada

        # Pago: la mayoría cerca del vencimiento; algunas atrasadas; las recientes, pendientes
        r = random.random()
        if r < 0.75:
            f_pago = venc + timedelta(days=random.randint(-8, 2))
        elif r < 0.95:
            f_pago = venc + timedelta(days=random.randint(6, 40))
        else:
            f_pago = None
        if f_pago and f_pago <= CORTE:
            n_pago += 1
            pagos.append([f"OP-{n_pago:06d}", id_fac, fmt_fecha(f_pago), fmt_importe(imp_fac)])

    escribir("ordenes_compra.csv", ["id_oc", "fecha_oc", "id_proveedor", "rubro", "importe",
                                    "fecha_entrega_pactada", "fecha_entrega_real", "estado"], ocs)
    escribir("facturas.csv", ["id_factura", "id_oc", "id_proveedor", "fecha_factura", "fecha_vencimiento",
                              "importe"], facturas)
    escribir("pagos.csv", ["id_pago", "id_factura", "fecha_pago", "importe"], pagos)
    print(f"proveedores: {len(filas_prov)} · órdenes: {len(ocs)} · facturas: {len(facturas)} · pagos: {len(pagos)}")


if __name__ == "__main__":
    main()
