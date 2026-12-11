
DROP TABLE IF EXISTS turno CASCADE;
DROP TABLE IF EXISTS incidencia CASCADE;
DROP TABLE IF EXISTS horario CASCADE;
DROP TABLE IF EXISTS supervisor CASCADE;
DROP TABLE IF EXISTS agente CASCADE;
DROP TABLE IF EXISTS institucion CASCADE;
DROP TABLE IF EXISTS registro_seguridad CASCADE;

CREATE TABLE institucion (
    id_institucion TEXT PRIMARY KEY CHECK (id_institucion ~ '^E[0-9]{2,}$'),
    nombre TEXT NOT NULL,
    ruc TEXT UNIQUE,
    direccion TEXT,
    telefono TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT timezone('utc'::text, now()) NOT NULL
);

CREATE TABLE agente (
    id_agente TEXT PRIMARY KEY CHECK (id_agente ~ '^A[0-9]{2,}$'),
    id_institucion TEXT NOT NULL REFERENCES institucion(id_institucion),
    nombre_agente TEXT NOT NULL,
    dni TEXT UNIQUE,
    telefono TEXT,
    cargo TEXT,
    fecha_ingreso DATE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT timezone('utc'::text, now()) NOT NULL
);
CREATE TABLE supervisor (
    id_supervisor TEXT PRIMARY KEY CHECK (id_supervisor ~ '^S[0-9]{2,}$'),
    nombre_supervisor TEXT NOT NULL,
    dni TEXT UNIQUE,
    telefono TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT timezone('utc'::text, now()) NOT NULL
);
CREATE TABLE horario (
    id_horario TEXT PRIMARY KEY CHECK (id_horario ~ '^H[0-9]{2,}$'),
    nombre TEXT NOT NULL,
    hora_inicio TIME NOT NULL,
    hora_fin TIME NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT timezone('utc'::text, now()) NOT NULL
);

CREATE TABLE incidencia (
    id_incidencia TEXT PRIMARY KEY CHECK (id_incidencia ~ '^I[0-9]{2,}$'),
    tipo TEXT NOT NULL,
    descripcion TEXT,
    nivel_gravedad TEXT CHECK (nivel_gravedad IN ('Baja', 'Media', 'Alta')),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT timezone('utc'::text, now()) NOT NULL
);
CREATE TABLE turno (
    id_turno TEXT PRIMARY KEY CHECK (id_turno ~ '^T[0-9]{2,}$'),
    id_agente TEXT NOT NULL REFERENCES agente(id_agente),
    id_horario TEXT NOT NULL REFERENCES horario(id_horario),
    id_incidencia TEXT REFERENCES incidencia(id_incidencia) ON DELETE SET NULL,
    id_supervisor TEXT NOT NULL REFERENCES supervisor(id_supervisor),
    fecha_turno DATE NOT NULL,
    observaciones TEXT,
    estado TEXT DEFAULT 'Activo',
    asistencia TEXT DEFAULT 'Pendiente'
        CHECK (asistencia IN ('Pendiente', 'Asistió', 'Faltó', 'Tardanza')),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT timezone('utc'::text, now()) NOT NULL,
    -- Un agente no puede tener dos veces el mismo horario el mismo día
    UNIQUE (id_agente, fecha_turno, id_horario)
);
ALTER TABLE institucion ENABLE ROW LEVEL SECURITY;
ALTER TABLE agente ENABLE ROW LEVEL SECURITY;
ALTER TABLE supervisor ENABLE ROW LEVEL SECURITY;
ALTER TABLE horario ENABLE ROW LEVEL SECURITY;
ALTER TABLE incidencia ENABLE ROW LEVEL SECURITY;
ALTER TABLE turno ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Public_Access_Institucion" ON institucion FOR ALL USING (true) WITH CHECK (true);
CREATE POLICY "Public_Access_Agente" ON agente FOR ALL USING (true) WITH CHECK (true);
CREATE POLICY "Public_Access_Supervisor" ON supervisor FOR ALL USING (true) WITH CHECK (true);
CREATE POLICY "Public_Access_Horario" ON horario FOR ALL USING (true) WITH CHECK (true);
CREATE POLICY "Public_Access_Incidencia" ON incidencia FOR ALL USING (true) WITH CHECK (true);
CREATE POLICY "Public_Access_Turno" ON turno FOR ALL USING (true) WITH CHECK (true);

GRANT SELECT, INSERT, UPDATE, DELETE ON
    institucion, agente, supervisor, horario, incidencia, turno
TO anon, authenticated;
