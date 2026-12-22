CREATE TABLE IF NOT EXISTS grand_prix (
    id TEXT PRIMARY KEY,
    season INTEGER NOT NULL CHECK (season = 2026),
    round INTEGER NOT NULL,
    name TEXT NOT NULL,
    circuit_name TEXT,
    country TEXT,
    start_date TEXT,
    end_date TEXT,
    UNIQUE (season, round)
);

CREATE TABLE IF NOT EXISTS drivers (
    id TEXT PRIMARY KEY,
    driver_number INTEGER,
    code TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    nationality TEXT
);

CREATE TABLE IF NOT EXISTS sessions (
    id TEXT PRIMARY KEY,
    grand_prix_id TEXT NOT NULL REFERENCES grand_prix(id) ON DELETE CASCADE,
    session_type TEXT NOT NULL CHECK (
        session_type IN (
            'practice_1',
            'practice_2',
            'practice_3',
            'sprint_qualifying',
            'sprint',
            'qualifying',
            'race'
        )
    ),
    starts_at TEXT,
    UNIQUE (grand_prix_id, session_type)
);

CREATE TABLE IF NOT EXISTS results (
    session_id TEXT NOT NULL REFERENCES sessions(id) ON DELETE CASCADE,
    position INTEGER CHECK (position IS NULL OR position > 0),
    driver_id TEXT NOT NULL REFERENCES drivers(id),
    team_name TEXT,
    points REAL,
    status TEXT,
    time TEXT,
    gap TEXT,
    laps INTEGER,
    PRIMARY KEY (session_id, position),
    UNIQUE (session_id, driver_id)
);

CREATE INDEX IF NOT EXISTS idx_grand_prix_round
    ON grand_prix (round);

CREATE INDEX IF NOT EXISTS idx_sessions_grand_prix_start
    ON sessions (grand_prix_id, starts_at);

CREATE INDEX IF NOT EXISTS idx_results_driver
    ON results (driver_id, session_id);
