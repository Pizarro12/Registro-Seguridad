# servicios.py
# Capa 2: Servicios (conexión a Supabase, validaciones, consultas y reporte)
import re
from datetime import datetime
import streamlit as st
from supabase import create_client, Client

# ==========================================
# 1. CONEXIÓN A SUPABASE
# ==========================================
# Las claves no van en el código: se leen de Secrets
URL = st.secrets["SUPABASE_URL"]
KEY = st.secrets["SUPABASE_KEY"]

db: Client = create_client(URL, KEY)

# Valores permitidos (los mismos que valida la base de datos)
ASISTENCIAS = ["Pendiente", "Asistió", "Faltó", "Tardanza"]
GRAVEDADES = ["Baja", "Media", "Alta"]


# ==========================================
# 2. VALIDACIONES DE ENTRADA (consola)
# ==========================================
def pedir_texto(mensaje):
    """Pide un texto obligatorio (no permite vacío)."""
    while True:
        valor = input(mensaje).strip()
        if valor != "":
            return valor
        print("❌ Error: Este campo no puede estar vacío.")


def pedir_opcional(mensaje):
    """Pide un texto que se puede omitir con Enter (devuelve None)."""
    valor = input(mensaje + " (Enter para omitir): ").strip()
    return valor if valor != "" else None


def pedir_entero(mensaje, minimo=None, maximo=None):
    """Pide un número entero y opcionalmente valida un rango."""
    while True:
        try:
            numero = int(input(mensaje))
        except ValueError:
            print("❌ Error: Ingresa un número entero válido.")
            continue
        if minimo is not None and numero < minimo:
            print(f"❌ Error: El valor debe ser mayor o igual a {minimo}.")
        elif maximo is not None and numero > maximo:
            print(f"❌ Error: El valor debe ser menor o igual a {maximo}.")
        else:
            return numero


def pedir_digitos(mensaje, cantidad):
    """Pide un texto de solo números con largo exacto (DNI, RUC)."""
    while True:
        valor = input(mensaje).strip()
        if valor.isdigit() and len(valor) == cantidad:
            return valor
        print(f"❌ Error: Deben ser exactamente {cantidad} dígitos.")


def pedir_fecha(mensaje):
    """Pide una fecha en formato AAAA-MM-DD."""
    while True:
        valor = input(mensaje).strip()
        try:
            datetime.strptime(valor, "%Y-%m-%d")
            return valor
        except ValueError:
            print("❌ Error: Usa el formato AAAA-MM-DD (Ej. 2026-11-20).")


def pedir_hora(mensaje):
    """Pide una hora en formato HH:MM."""
    while True:
        valor = input(mensaje).strip()
        try:
            datetime.strptime(valor, "%H:%M")
            return valor
        except ValueError:
            print("❌ Error: Usa el formato HH:MM (Ej. 08:00).")


def seleccionar_de_lista(titulo, registros, texto_item):
    """
    Muestra una lista numerada y devuelve el elemento elegido.
    Devuelve None si la lista está vacía.
    """
    if not registros:
        print(f"⚠️ No hay registros disponibles en: {titulo}")
        return None

    print(f"\n--- {titulo} ---")
    for indice, item in enumerate(registros, start=1):
        print(f"{indice}. {texto_item(item)}")

    eleccion = pedir_entero("Elige un número de la lista: ", minimo=1, maximo=len(registros))
    return registros[eleccion - 1]


# ==========================================
# 3. IDs ESCRITOS POR EL USUARIO (S01, A01, ...)
# ==========================================
# tabla -> (columna del ID, letra del ID)
IDS = {
    "institucion": ("id_institucion", "E"),
    "agente": ("id_agente", "A"),
    "supervisor": ("id_supervisor", "S"),
    "horario": ("id_horario", "H"),
    "incidencia": ("id_incidencia", "I"),
    "turno": ("id_turno", "T"),
}


def ultimo_id(tabla):
    """Devuelve el ID del último registro guardado en la tabla (o None)."""
    columna = IDS[tabla][0]
    datos = (db.table(tabla).select(columna)
             .order("created_at", desc=True).limit(1).execute().data)
    return datos[0][columna] if datos else None


def sugerir_id(tabla, ultimo):
    """A partir del último ID sugiere el siguiente (S03 -> S04)."""
    letra = IDS[tabla][1]
    if ultimo and re.fullmatch(letra + r"\d+", ultimo):
        numero = ultimo[len(letra):]
        return letra + str(int(numero) + 1).zfill(len(numero))
    return letra + "01"


def validar_id(tabla, valor):
    """Devuelve un mensaje de error, o None si el ID es válido y está libre."""
    columna, letra = IDS[tabla]
    if not re.fullmatch(letra + r"\d{2,}", valor):
        return f"El ID debe ser la letra {letra} y al menos 2 números (Ej. {letra}01)."
    if db.table(tabla).select(columna).eq(columna, valor).execute().data:
        return f"El ID {valor} ya existe. Usa otro."
    return None


def pedir_id(tabla):
    """Muestra el último ID registrado y pide uno nuevo por consola."""
    ultimo = ultimo_id(tabla)
    print(f"   Último ID registrado: {ultimo or 'ninguno todavía'}")
    while True:
        valor = input(f"ID (Ej. {sugerir_id(tabla, ultimo)}): ").strip().upper()
        error = validar_id(tabla, valor)
        if error is None:
            return valor
        print(f"❌ Error: {error}")


# ==========================================
# 4. CONSULTAS COMPARTIDAS (consola y web)
# ==========================================
# Trae el turno junto con los nombres de sus tablas relacionadas
CONSULTA_TURNOS = ("*, agente(nombre_agente), horario(nombre, hora_inicio, hora_fin), "
                   "incidencia(tipo), supervisor(nombre_supervisor)")


def consultar_turnos():
    """Devuelve todos los turnos, los más recientes primero."""
    return (db.table("turno").select(CONSULTA_TURNOS)
            .order("fecha_turno", desc=True).execute().data)


def texto_horario(h):
    """Ej.: Mañana (06:00 - 14:00)"""
    return f"{h['nombre']} ({h['hora_inicio'][:5]} - {h['hora_fin'][:5]})"


def texto_incidencia(t):
    """Nombre de la incidencia del turno, o 'Sin novedad'."""
    return t["incidencia"]["tipo"] if t["incidencia"] else "Sin novedad"


def texto_turno(t):
    """Una línea de texto con los datos de un turno."""
    return (f"[{t['id_turno']}] {t['fecha_turno']} | {t['agente']['nombre_agente']} | "
            f"{texto_horario(t['horario'])} | Incidencia: {texto_incidencia(t)} | "
            f"Sup: {t['supervisor']['nombre_supervisor']} | Asistencia: {t['asistencia']}")


# ==========================================
# 5. REPORTE: TURNOS POR AGENTE
# ==========================================
def reporte_por_agente():
    """Devuelve una fila por agente con sus totales de turnos."""
    agentes = db.table("agente").select("id_agente, nombre_agente").execute().data
    turnos = db.table("turno").select("id_agente, id_incidencia, asistencia").execute().data

    reporte = []
    for a in agentes:
        suyos = [t for t in turnos if t["id_agente"] == a["id_agente"]]
        con_incidencia = len([t for t in suyos if t["id_incidencia"] is not None])
        reporte.append({
            "Agente": a["nombre_agente"],
            "Turnos": len(suyos),
            "Incidencias": con_incidencia,
            "Sin novedad": len(suyos) - con_incidencia,
            "Faltas": len([t for t in suyos if t["asistencia"] == "Faltó"]),
            "Tardanzas": len([t for t in suyos if t["asistencia"] == "Tardanza"]),
        })
    return reporte
