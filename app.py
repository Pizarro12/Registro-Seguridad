# app.py
# Capa 3 (Vista Web): Sistema de Registro de Seguridad con Streamlit
# Ejecutar con:  streamlit run app.py
import streamlit as st
from servicios import (db, consultar_turnos, texto_turno, texto_horario, texto_incidencia,
                       reporte_por_agente, ultimo_id, sugerir_id, validar_id,
                       ASISTENCIAS, GRAVEDADES)
from modelos import Institucion, Agente, Supervisor, Horario, Incidencia, Turno

st.set_page_config(page_title="Registro de Seguridad", page_icon="🛡️", layout="wide")


# ==========================================
# FUNCIONES AUXILIARES
# ==========================================
def dni_valido(texto, cantidad):
    return texto.strip().isdigit() and len(texto.strip()) == cantidad


def campo_id(tabla, etiqueta="ID"):
    """Muestra el último ID registrado y un campo con el siguiente sugerido (editable)."""
    ultimo = ultimo_id(tabla)
    st.caption(f"Último ID registrado: **{ultimo or 'ninguno todavía'}**")
    return st.text_input(etiqueta, value=sugerir_id(tabla, ultimo)).strip().upper()


def listado(tabla, vacio):
    """Muestra una tabla de Supabase (sin la columna created_at)."""
    datos = db.table(tabla).select("*").execute().data
    if datos:
        st.dataframe([{k: v for k, v in fila.items() if k != "created_at"} for fila in datos])
    else:
        st.info(vacio)


def guardar(tabla, objeto, mensaje, error):
    """Inserta un objeto en Supabase; si sale bien, recarga la página con un mensaje."""
    try:
        db.table(tabla).insert(objeto.to_dict()).execute()
        st.session_state.mensaje = mensaje
        st.rerun()
    except Exception as e:
        st.error(f"❌ {error}: {e}")


def actualizar_turno(id_turno, cambio, mensaje):
    try:
        db.table("turno").update(cambio).eq("id_turno", id_turno).execute()
        st.session_state.mensaje = mensaje
        st.rerun()
    except Exception as e:
        st.error(f"❌ Error al actualizar el turno: {e}")


def tabla_turnos(turnos):
    """Convierte los turnos en filas con columnas legibles."""
    return [{
        "ID": t["id_turno"],
        "Fecha": t["fecha_turno"],
        "Agente": t["agente"]["nombre_agente"],
        "Horario": texto_horario(t["horario"]),
        "Incidencia": texto_incidencia(t),
        "Supervisor": t["supervisor"]["nombre_supervisor"],
        "Asistencia": t["asistencia"],
    } for t in turnos]


# ==========================================
# MENÚ LATERAL
# ==========================================
st.sidebar.title("🛡️ Seguridad")
opcion = st.sidebar.radio("Ir a:", [
    "🏢 Instituciones",
    "👮 Agentes",
    "🧑‍💼 Supervisores",
    "🕒 Horarios",
    "🚨 Incidencias",
    "📝 Turnos",
    "📊 Reporte de Agentes",
])

# Mensaje que sobrevive al st.rerun() (se muestra una sola vez)
if "mensaje" in st.session_state:
    st.success(st.session_state.pop("mensaje"))


# ==========================================
# 1. INSTITUCIONES
# ==========================================
if opcion == "🏢 Instituciones":
    st.header("🏢 Instituciones / Empresas")
    tab1, tab2 = st.tabs(["📋 Listado", "➕ Registrar"])

    with tab1:
        listado("institucion", "No hay instituciones registradas.")

    with tab2:
        with st.form("form_institucion", clear_on_submit=True):
            id_i = campo_id("institucion", "ID de la institución")
            nom = st.text_input("Nombre de la institución")
            ruc = st.text_input("RUC (11 dígitos)", max_chars=11)
            direc = st.text_input("Dirección")
            tel = st.text_input("Teléfono")
            if st.form_submit_button("Guardar"):
                error_id = validar_id("institucion", id_i)
                if error_id:
                    st.warning(error_id)
                elif not nom.strip():
                    st.warning("Escribe el nombre de la institución.")
                elif not dni_valido(ruc, 11):
                    st.warning("El RUC debe tener exactamente 11 dígitos.")
                else:
                    guardar("institucion",
                            Institucion(id_i, nom.strip(), ruc.strip(), direc.strip() or None, tel.strip() or None),
                            "✅ Institución registrada.", "No se pudo registrar (¿RUC repetido?)")

# ==========================================
# 2. AGENTES
# ==========================================
elif opcion == "👮 Agentes":
    st.header("👮 Agentes de Seguridad")
    tab1, tab2 = st.tabs(["📋 Listado", "➕ Registrar"])

    with tab1:
        listado("agente", "No hay agentes registrados.")

    with tab2:
        instituciones = db.table("institucion").select("*").execute().data
        if not instituciones:
            st.warning("⚠️ Primero registra una institución.")
        else:
            map_inst = {f"[{i['id_institucion']}] {i['nombre']} (RUC: {i['ruc']})": i for i in instituciones}
            with st.form("form_agente", clear_on_submit=True):
                id_a = campo_id("agente", "ID del agente")
                inst = map_inst[st.selectbox("Institución", list(map_inst.keys()))]
                nom = st.text_input("Nombre del agente")
                c1, c2 = st.columns(2)
                dni = c1.text_input("DNI (8 dígitos)", max_chars=8)
                tel = c2.text_input("Teléfono")
                cargo = c1.text_input("Cargo")
                fecha = c2.date_input("Fecha de ingreso")
                if st.form_submit_button("Guardar"):
                    error_id = validar_id("agente", id_a)
                    if error_id:
                        st.warning(error_id)
                    elif not nom.strip():
                        st.warning("Escribe el nombre del agente.")
                    elif not dni_valido(dni, 8):
                        st.warning("El DNI debe tener exactamente 8 dígitos.")
                    else:
                        guardar("agente",
                                Agente(id_a, inst["id_institucion"], nom.strip(), dni.strip(),
                                       tel.strip() or None, cargo.strip() or None, str(fecha)),
                                "✅ Agente registrado.", "No se pudo registrar (¿DNI repetido?)")

# ==========================================
# 3. SUPERVISORES
# ==========================================
elif opcion == "🧑‍💼 Supervisores":
    st.header("🧑‍💼 Supervisores")
    tab1, tab2 = st.tabs(["📋 Listado", "➕ Registrar"])

    with tab1:
        listado("supervisor", "No hay supervisores registrados.")

    with tab2:
        with st.form("form_supervisor", clear_on_submit=True):
            id_s = campo_id("supervisor", "ID del supervisor")
            nom = st.text_input("Nombre del supervisor")
            dni = st.text_input("DNI (8 dígitos)", max_chars=8)
            tel = st.text_input("Teléfono")
            if st.form_submit_button("Guardar"):
                error_id = validar_id("supervisor", id_s)
                if error_id:
                    st.warning(error_id)
                elif not nom.strip():
                    st.warning("Escribe el nombre del supervisor.")
                elif not dni_valido(dni, 8):
                    st.warning("El DNI debe tener exactamente 8 dígitos.")
                else:
                    guardar("supervisor", Supervisor(id_s, nom.strip(), dni.strip(), tel.strip() or None),
                            "✅ Supervisor registrado.", "No se pudo registrar (¿DNI repetido?)")

# ==========================================
# 4. HORARIOS
# ==========================================
elif opcion == "🕒 Horarios":
    st.header("🕒 Horarios")
    tab1, tab2 = st.tabs(["📋 Listado", "➕ Registrar"])

    with tab1:
        listado("horario", "No hay horarios registrados.")

    with tab2:
        with st.form("form_horario", clear_on_submit=True):
            id_h = campo_id("horario", "ID del horario")
            nom = st.text_input("Nombre del horario (Mañana / Tarde / Noche)")
            c1, c2 = st.columns(2)
            inicio = c1.time_input("Hora de inicio")
            fin = c2.time_input("Hora de fin")
            if st.form_submit_button("Guardar"):
                error_id = validar_id("horario", id_h)
                if error_id:
                    st.warning(error_id)
                elif not nom.strip():
                    st.warning("Escribe el nombre del horario.")
                else:
                    guardar("horario",
                            Horario(id_h, nom.strip(), inicio.strftime("%H:%M"), fin.strftime("%H:%M")),
                            "✅ Horario registrado.", "No se pudo registrar el horario")

# ==========================================
# 5. INCIDENCIAS
# ==========================================
elif opcion == "🚨 Incidencias":
    st.header("🚨 Incidencias")
    tab1, tab2 = st.tabs(["📋 Listado", "➕ Registrar"])

    with tab1:
        listado("incidencia", "No hay incidencias registradas.")

    with tab2:
        with st.form("form_incidencia", clear_on_submit=True):
            id_i = campo_id("incidencia", "ID de la incidencia")
            tipo = st.text_input("Tipo de incidencia (Ej. Robo, Falla de alarma)")
            desc = st.text_area("Descripción")
            nivel = st.selectbox("Nivel de gravedad", GRAVEDADES)
            if st.form_submit_button("Guardar"):
                error_id = validar_id("incidencia", id_i)
                if error_id:
                    st.warning(error_id)
                elif not tipo.strip():
                    st.warning("Escribe el tipo de incidencia.")
                else:
                    guardar("incidencia", Incidencia(id_i, tipo.strip(), desc.strip() or None, nivel),
                            "✅ Incidencia registrada.", "No se pudo registrar la incidencia")

# ==========================================
# 6. TURNOS
# ==========================================
elif opcion == "📝 Turnos":
    st.header("📝 Gestión de Turnos")
    tab1, tab2, tab3 = st.tabs(["📋 Ver y Buscar", "➕ Nuevo Turno", "✏️ Incidencia / Asistencia"])

    incidencias = db.table("incidencia").select("*").execute().data
    # "Sin novedad" = sin incidencia (None)
    map_inc = {"Sin novedad": None}
    for i in incidencias:
        map_inc[f"{i['tipo']} (Gravedad: {i['nivel_gravedad']})"] = i

    # ---------- VER Y BUSCAR ----------
    with tab1:
        turnos = consultar_turnos()
        if not turnos:
            st.info("No hay turnos registrados.")
        else:
            f1, f2 = st.columns(2)
            buscar_agente = f1.text_input("🔎 Buscar por nombre de agente")
            usar_fecha = f2.checkbox("📅 Filtrar por fecha")
            fecha_buscar = f2.date_input("Fecha a buscar", disabled=not usar_fecha)

            encontrados = [
                t for t in turnos
                if buscar_agente.strip().lower() in t["agente"]["nombre_agente"].lower()
                and (not usar_fecha or t["fecha_turno"] == str(fecha_buscar))
            ]
            st.caption(f"{len(encontrados)} turno(s) encontrado(s)")
            if encontrados:
                st.dataframe(tabla_turnos(encontrados))
            else:
                st.warning("No se encontraron turnos con esos filtros.")

    # ---------- NUEVO TURNO ----------
    with tab2:
        agentes = db.table("agente").select("*").execute().data
        horarios = db.table("horario").select("*").execute().data
        supervisores = db.table("supervisor").select("*").execute().data

        if not agentes or not horarios or not supervisores:
            st.warning("⚠️ Necesitas al menos 1 agente, 1 horario y 1 supervisor.")
        else:
            map_agente = {f"[{a['id_agente']}] {a['nombre_agente']} (DNI: {a['dni']})": a for a in agentes}
            map_horario = {texto_horario(h): h for h in horarios}
            map_sup = {f"[{s['id_supervisor']}] {s['nombre_supervisor']} (DNI: {s['dni']})": s for s in supervisores}

            with st.form("form_turno", clear_on_submit=True):
                id_t = campo_id("turno", "ID del turno")
                c1, c2 = st.columns(2)
                agente = map_agente[c1.selectbox("Agente", list(map_agente.keys()))]
                horario = map_horario[c2.selectbox("Horario", list(map_horario.keys()))]
                sup = map_sup[c1.selectbox("Supervisor", list(map_sup.keys()))]
                fecha = c2.date_input("Fecha del turno")
                inc = map_inc[st.selectbox("Incidencia", list(map_inc.keys()))]
                obs = st.text_area("Observaciones")
                if st.form_submit_button("Guardar Turno"):
                    error_id = validar_id("turno", id_t)
                    if error_id:
                        st.warning(error_id)
                    else:
                        guardar("turno",
                            Turno(id_t, agente["id_agente"], horario["id_horario"], sup["id_supervisor"],
                                  str(fecha), inc["id_incidencia"] if inc else None, obs.strip() or None),
                            "✅ Turno registrado.",
                            "No se pudo guardar (¿el agente ya tiene ese horario ese día?)")

    # ---------- INCIDENCIA / ASISTENCIA ----------
    with tab3:
        turnos = consultar_turnos()
        if not turnos:
            st.info("No hay turnos para actualizar.")
        else:
            map_turno = {texto_turno(t): t for t in turnos}
            turno = map_turno[st.selectbox("Selecciona el turno", list(map_turno.keys()))]

            col_a, col_b = st.columns(2)

            with col_a:
                st.subheader("🚨 Incidencia")
                nueva = map_inc[st.selectbox("Asignar / cambiar incidencia", list(map_inc.keys()))]
                if st.button("Actualizar Incidencia"):
                    actualizar_turno(turno["id_turno"],
                                     {"id_incidencia": nueva["id_incidencia"] if nueva else None},
                                     "✅ Incidencia del turno actualizada.")

            with col_b:
                st.subheader("✅ Asistencia")
                pos = ASISTENCIAS.index(turno["asistencia"]) if turno["asistencia"] in ASISTENCIAS else 0
                asistencia = st.selectbox("Marcar asistencia", ASISTENCIAS, index=pos)
                if st.button("Actualizar Asistencia"):
                    actualizar_turno(turno["id_turno"], {"asistencia": asistencia},
                                     f"✅ Asistencia marcada como '{asistencia}'.")

# ==========================================
# 7. REPORTE DE AGENTES
# ==========================================
elif opcion == "📊 Reporte de Agentes":
    st.header("📊 Reporte de Turnos por Agente")
    reporte = reporte_por_agente()

    if not reporte:
        st.info("No hay agentes registrados.")
    else:
        m1, m2, m3 = st.columns(3)
        m1.metric("Total de Turnos", sum(r["Turnos"] for r in reporte))
        m2.metric("Total de Incidencias", sum(r["Incidencias"] for r in reporte))
        m3.metric("Faltas + Tardanzas", sum(r["Faltas"] + r["Tardanzas"] for r in reporte))

        st.dataframe(reporte)
