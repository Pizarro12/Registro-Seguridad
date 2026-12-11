# modelos.py
# Capa 1: Modelos (clases que representan las tablas de la base de datos)
# Los IDs los escribe el usuario (E01, A01, S01, H01, I01, T01)


# Clase base: HERENCIA para Agente y Supervisor
class Persona:
    def __init__(self, nombre, dni, telefono):
        self.nombre = nombre
        self.dni = dni
        self.telefono = telefono


class Institucion:
    def __init__(self, id_institucion, nombre, ruc, direccion, telefono):
        self.id_institucion = id_institucion
        self.nombre = nombre
        self.ruc = ruc
        self.direccion = direccion
        self.telefono = telefono

    def to_dict(self):
        return {
            "id_institucion": self.id_institucion,
            "nombre": self.nombre,
            "ruc": self.ruc,
            "direccion": self.direccion,
            "telefono": self.telefono,
        }


class Agente(Persona):
    def __init__(self, id_agente, id_institucion, nombre, dni, telefono, cargo, fecha_ingreso):
        super().__init__(nombre, dni, telefono)
        self.id_agente = id_agente
        self.id_institucion = id_institucion
        self.cargo = cargo
        self.fecha_ingreso = fecha_ingreso

    def to_dict(self):
        return {
            "id_agente": self.id_agente,
            "id_institucion": self.id_institucion,
            "nombre_agente": self.nombre,
            "dni": self.dni,
            "telefono": self.telefono,
            "cargo": self.cargo,
            "fecha_ingreso": self.fecha_ingreso,
        }


class Supervisor(Persona):
    def __init__(self, id_supervisor, nombre, dni, telefono):
        super().__init__(nombre, dni, telefono)
        self.id_supervisor = id_supervisor

    def to_dict(self):
        return {
            "id_supervisor": self.id_supervisor,
            "nombre_supervisor": self.nombre,
            "dni": self.dni,
            "telefono": self.telefono,
        }


class Horario:
    def __init__(self, id_horario, nombre, hora_inicio, hora_fin):
        self.id_horario = id_horario
        self.nombre = nombre
        self.hora_inicio = hora_inicio
        self.hora_fin = hora_fin

    def to_dict(self):
        return {
            "id_horario": self.id_horario,
            "nombre": self.nombre,
            "hora_inicio": self.hora_inicio,
            "hora_fin": self.hora_fin,
        }


class Incidencia:
    def __init__(self, id_incidencia, tipo, descripcion, nivel_gravedad):
        self.id_incidencia = id_incidencia
        self.tipo = tipo
        self.descripcion = descripcion
        self.nivel_gravedad = nivel_gravedad

    def to_dict(self):
        return {
            "id_incidencia": self.id_incidencia,
            "tipo": self.tipo,
            "descripcion": self.descripcion,
            "nivel_gravedad": self.nivel_gravedad,
        }


class Turno:
    # Tabla central: une agente, horario, supervisor e incidencia
    def __init__(self, id_turno, id_agente, id_horario, id_supervisor, fecha_turno,
                 id_incidencia=None, observaciones=None,
                 estado="Activo", asistencia="Pendiente"):
        self.id_turno = id_turno
        self.id_agente = id_agente
        self.id_horario = id_horario
        self.id_supervisor = id_supervisor
        self.fecha_turno = fecha_turno
        self.id_incidencia = id_incidencia  # None = Sin novedad
        self.observaciones = observaciones
        self.estado = estado
        self.asistencia = asistencia        # Pendiente / Asistió / Faltó / Tardanza

    def to_dict(self):
        return {
            "id_turno": self.id_turno,
            "id_agente": self.id_agente,
            "id_horario": self.id_horario,
            "id_supervisor": self.id_supervisor,
            "fecha_turno": self.fecha_turno,
            "id_incidencia": self.id_incidencia,
            "observaciones": self.observaciones,
            "estado": self.estado,
            "asistencia": self.asistencia,
        }
