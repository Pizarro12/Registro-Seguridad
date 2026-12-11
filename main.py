# main.py
# Capa 3: Controlador de consola del Sistema de Registro de Seguridad
from servicios import (db, pedir_texto, pedir_opcional, pedir_entero, pedir_digitos,
                       pedir_fecha, pedir_hora, pedir_id, seleccionar_de_lista,
                       consultar_turnos, texto_turno, texto_horario,
                       reporte_por_agente, ASISTENCIAS, GRAVEDADES)
from modelos import Institucion, Agente, Supervisor, Horario, Incidencia, Turno


# ==========================================
# REGISTROS
# ==========================================
def registrar_institucion():
    print("\n--- REGISTRO DE INSTITUCIÓN / EMPRESA ---")
    id_i = pedir_id("institucion")
    nom = pedir_texto("Nombre de la institución: ")
    ruc = pedir_digitos("RUC (11 dígitos): ", 11)
    direc = pedir_opcional("Dirección")
    tel = pedir_opcional("Teléfono")

    try:
        db.table("institucion").insert(Institucion(id_i, nom, ruc, direc, tel).to_dict()).execute()
        print("✅ Institución registrada.")
    except Exception as e:
        print(f"❌ No se pudo registrar (¿RUC repetido?): {e}")


def registrar_agente():
    print("\n--- REGISTRO DE AGENTE ---")
    instituciones = db.table("institucion").select("*").execute().data
    inst = seleccionar_de_lista("INSTITUCIÓN DEL AGENTE", instituciones,
                                lambda i: f"[{i['id_institucion']}] {i['nombre']} (RUC: {i['ruc']})")
    if not inst:
        print("⚠️ Primero registra una institución.")
        return

    id_a = pedir_id("agente")
    nom = pedir_texto("Nombre del agente: ")
    dni = pedir_digitos("DNI (8 dígitos): ", 8)
    tel = pedir_opcional("Teléfono")
    cargo = pedir_opcional("Cargo")
    fecha = pedir_fecha("Fecha de ingreso (AAAA-MM-DD): ")

    try:
        nuevo = Agente(id_a, inst["id_institucion"], nom, dni, tel, cargo, fecha)
        db.table("agente").insert(nuevo.to_dict()).execute()
        print("✅ Agente registrado.")
    except Exception as e:
        print(f"❌ No se pudo registrar (¿DNI repetido?): {e}")


def registrar_supervisor():
    print("\n--- REGISTRO DE SUPERVISOR ---")
    id_s = pedir_id("supervisor")
    nom = pedir_texto("Nombre del supervisor: ")
    dni = pedir_digitos("DNI (8 dígitos): ", 8)
    tel = pedir_opcional("Teléfono")

    try:
        db.table("supervisor").insert(Supervisor(id_s, nom, dni, tel).to_dict()).execute()
        print("✅ Supervisor registrado.")
    except Exception as e:
        print(f"❌ No se pudo registrar (¿DNI repetido?): {e}")


def registrar_horario():
    print("\n--- REGISTRO DE HORARIO ---")
    id_h = pedir_id("horario")
    nom = pedir_texto("Nombre del horario (Mañana / Tarde / Noche): ")
    inicio = pedir_hora("Hora de inicio (HH:MM): ")
    fin = pedir_hora("Hora de fin (HH:MM): ")

    try:
        db.table("horario").insert(Horario(id_h, nom, inicio, fin).to_dict()).execute()
        print("✅ Horario registrado.")
    except Exception as e:
        print(f"❌ No se pudo registrar el horario: {e}")


def registrar_incidencia():
    print("\n--- REGISTRO DE INCIDENCIA ---")
    id_i = pedir_id("incidencia")
    tipo = pedir_texto("Tipo de incidencia (Ej. Robo, Falla de alarma): ")
    desc = pedir_opcional("Descripción")
    nivel = seleccionar_de_lista("NIVEL DE GRAVEDAD", GRAVEDADES, lambda g: g)

    try:
        db.table("incidencia").insert(Incidencia(id_i, tipo, desc, nivel).to_dict()).execute()
        print("✅ Incidencia registrada.")
    except Exception as e:
        print(f"❌ No se pudo registrar la incidencia: {e}")


def registrar_turno():
    print("\n========== NUEVO TURNO ==========")
    agentes = db.table("agente").select("*").execute().data
    horarios = db.table("horario").select("*").execute().data
    supervisores = db.table("supervisor").select("*").execute().data

    if not agentes or not horarios or not supervisores:
        print("⚠️ Necesitas al menos 1 agente, 1 horario y 1 supervisor.")
        return

    id_t = pedir_id("turno")
    agente = seleccionar_de_lista("SELECCIONA EL AGENTE", agentes,
                                  lambda a: f"[{a['id_agente']}] {a['nombre_agente']} (DNI: {a['dni']})")
    horario = seleccionar_de_lista("SELECCIONA EL HORARIO", horarios, texto_horario)
    supervisor = seleccionar_de_lista("SELECCIONA EL SUPERVISOR", supervisores,
                                      lambda s: f"[{s['id_supervisor']}] {s['nombre_supervisor']} (DNI: {s['dni']})")
    fecha = pedir_fecha("\nFecha del turno (AAAA-MM-DD): ")

    # Incidencia opcional: si no hubo, el turno queda "Sin novedad"
    id_incidencia = None
    incidencias = db.table("incidencia").select("*").execute().data
    if incidencias and pedir_texto("¿Hubo alguna incidencia? (s/n): ").lower() == "s":
        inc = seleccionar_de_lista("SELECCIONA LA INCIDENCIA", incidencias,
                                   lambda i: f"{i['tipo']} (Gravedad: {i['nivel_gravedad']})")
        id_incidencia = inc["id_incidencia"]

    obs = pedir_opcional("Observaciones")

    try:
        nuevo = Turno(id_t, agente["id_agente"], horario["id_horario"],
                      supervisor["id_supervisor"], fecha, id_incidencia, obs)
        db.table("turno").insert(nuevo.to_dict()).execute()
        print("✅ Turno registrado.")
    except Exception as e:
        print(f"❌ No se pudo guardar (¿el agente ya tiene ese horario ese día?): {e}")


# ==========================================
# CONSULTAS
# ==========================================
def ver_turnos():
    print("\n--- TURNOS REGISTRADOS ---")
    turnos = consultar_turnos()
    if not turnos:
        print("⚠️ No hay turnos registrados.")
        return
    for t in turnos:
        print(texto_turno(t))


def buscar_turnos():
    print("\n--- BUSCAR TURNOS ---")
    print("1. Por nombre de agente")
    print("2. Por fecha")
    modo = pedir_entero("Elige una opción (1 o 2): ", minimo=1, maximo=2)
    turnos = consultar_turnos()

    if modo == 1:
        nombre = pedir_texto("Nombre del agente: ").lower()
        encontrados = [t for t in turnos if nombre in t["agente"]["nombre_agente"].lower()]
    else:
        fecha = pedir_fecha("Fecha (AAAA-MM-DD): ")
        encontrados = [t for t in turnos if t["fecha_turno"] == fecha]

    if not encontrados:
        print("⚠️ No se encontraron turnos.")
        return
    for t in encontrados:
        print(texto_turno(t))


# ==========================================
# ACTUALIZAR TURNO
# ==========================================
def gestionar_turno():
    print("\n--- ASIGNAR INCIDENCIA / MARCAR ASISTENCIA ---")
    turno = seleccionar_de_lista("SELECCIONA EL TURNO", consultar_turnos(), texto_turno)
    if not turno:
        return

    print("\n1. Asignar o cambiar incidencia")
    print("2. Marcar asistencia")
    modo = pedir_entero("Elige una opción (1 o 2): ", minimo=1, maximo=2)

    try:
        if modo == 1:
            id_incidencia = None  # None = Sin novedad
            if pedir_texto("¿Dejar el turno 'Sin novedad'? (s/n): ").lower() != "s":
                incidencias = db.table("incidencia").select("*").execute().data
                inc = seleccionar_de_lista("SELECCIONA LA INCIDENCIA", incidencias,
                                           lambda i: f"{i['tipo']} (Gravedad: {i['nivel_gravedad']})")
                if not inc:
                    return
                id_incidencia = inc["id_incidencia"]
            cambio = {"id_incidencia": id_incidencia}
        else:
            cambio = {"asistencia": seleccionar_de_lista("ASISTENCIA", ASISTENCIAS, lambda a: a)}

        db.table("turno").update(cambio).eq("id_turno", turno["id_turno"]).execute()
        print("✅ Turno actualizado.")
    except Exception as e:
        print(f"❌ Error al actualizar el turno: {e}")


# ==========================================
# REPORTE
# ==========================================
def reporte_agentes():
    print("\n========== REPORTE DE TURNOS POR AGENTE ==========")
    reporte = reporte_por_agente()
    if not reporte:
        print("⚠️ No hay agentes registrados.")
        return

    print("\n" + "-" * 82)
    print(f"{'AGENTE':<26} {'TURNOS':>7} {'INCIDENCIAS':>12} {'SIN NOVEDAD':>12} {'FALTAS':>7} {'TARDANZAS':>10}")
    print("-" * 82)
    for r in reporte:
        print(f"{r['Agente']:<26} {r['Turnos']:>7} {r['Incidencias']:>12} "
              f"{r['Sin novedad']:>12} {r['Faltas']:>7} {r['Tardanzas']:>10}")
    print("-" * 82)


# ==========================================
# MENÚ
# ==========================================
def mostrar_menu():
    print("\n" + "=" * 46)
    print("🛡️  SISTEMA DE REGISTRO DE SEGURIDAD")
    print("=" * 46)
    print(" 1. 🏢 Registrar Institución")
    print(" 2. 👮 Registrar Agente")
    print(" 3. 🧑‍💼 Registrar Supervisor")
    print(" 4. 🕒 Registrar Horario")
    print(" 5. 🚨 Registrar Incidencia")
    print(" 6. 📝 Registrar Turno")
    print(" 7. 📋 Ver Turnos")
    print(" 8. 🔎 Buscar Turnos")
    print(" 9. ✏️  Incidencia / Asistencia de un Turno")
    print("10. 📊 Reporte de Turnos por Agente")
    print(" 0. ❌ Salir")
    print("=" * 46)


ACCIONES = {
    "1": registrar_institucion,
    "2": registrar_agente,
    "3": registrar_supervisor,
    "4": registrar_horario,
    "5": registrar_incidencia,
    "6": registrar_turno,
    "7": ver_turnos,
    "8": buscar_turnos,
    "9": gestionar_turno,
    "10": reporte_agentes,
}

if __name__ == "__main__":
    while True:
        mostrar_menu()
        opcion = pedir_texto("Seleccione una opción: ")

        if opcion == "0":
            print("Cerrando el sistema... ¡Hasta pronto! 👋")
            break
        elif opcion in ACCIONES:
            ACCIONES[opcion]()
        else:
            print("⚠️ Opción no válida. Elige un número del 0 al 10.")
