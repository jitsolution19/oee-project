-- ─────────────────────────────────────────
-- OEE Database Schema
-- PostgreSQL Init Script
-- ─────────────────────────────────────────

-- Machines table
CREATE TABLE IF NOT EXISTS machines (
    id          SERIAL PRIMARY KEY,
    machine_id  VARCHAR(50) UNIQUE NOT NULL,
    name        VARCHAR(100) NOT NULL,
    location    VARCHAR(100),
    ideal_cycle_time FLOAT DEFAULT 0.5,  -- minutes per part
    created_at  TIMESTAMP DEFAULT NOW()
);

-- Shifts table
CREATE TABLE IF NOT EXISTS shifts (
    id           SERIAL PRIMARY KEY,
    shift_name   VARCHAR(50) NOT NULL,   -- Morning / Evening / Night
    start_time   TIME NOT NULL,
    end_time     TIME NOT NULL,
    planned_time INTEGER NOT NULL        -- minutes
);

-- Production models table
CREATE TABLE IF NOT EXISTS production_models (
    id          SERIAL PRIMARY KEY,
    model_name  VARCHAR(100) NOT NULL,
    machine_id  VARCHAR(50) REFERENCES machines(machine_id),
    target_qty  INTEGER DEFAULT 0,
    created_at  TIMESTAMP DEFAULT NOW()
);

-- OEE records table (daily summary per machine per shift)
CREATE TABLE IF NOT EXISTS oee_records (
    id              SERIAL PRIMARY KEY,
    machine_id      VARCHAR(50) NOT NULL,
    shift_name      VARCHAR(50),
    record_date     DATE DEFAULT CURRENT_DATE,
    planned_time    FLOAT,     -- minutes
    run_time        FLOAT,     -- minutes
    total_parts     INTEGER,
    good_parts      INTEGER,
    reject_parts    INTEGER,
    availability    FLOAT,     -- %
    performance     FLOAT,     -- %
    quality         FLOAT,     -- %
    oee             FLOAT,     -- %
    created_at      TIMESTAMP DEFAULT NOW()
);

-- Downtime events table
CREATE TABLE IF NOT EXISTS downtime_events (
    id              SERIAL PRIMARY KEY,
    machine_id      VARCHAR(50) NOT NULL,
    start_time      TIMESTAMP NOT NULL,
    end_time        TIMESTAMP,
    duration_min    FLOAT,
    downtime_type   VARCHAR(50),  -- Maintenance/Material/Process/Setup/Manpower
    description     TEXT,
    created_at      TIMESTAMP DEFAULT NOW()
);

-- Alerts log table
CREATE TABLE IF NOT EXISTS alerts_log (
    id          SERIAL PRIMARY KEY,
    machine_id  VARCHAR(50),
    alert_type  VARCHAR(50),
    message     TEXT,
    oee_value   FLOAT,
    sent_at     TIMESTAMP DEFAULT NOW()
);

-- ─────────────────────────────────────────
-- Seed Data — Sample Machines & Shifts
-- ─────────────────────────────────────────

INSERT INTO machines (machine_id, name, location, ideal_cycle_time) VALUES
    ('PRESS_01', 'Press Machine 1',   'Shop Floor A', 0.5),
    ('PRESS_02', 'Press Machine 2',   'Shop Floor A', 0.5),
    ('LATHE_01', 'Lathe Machine 1',   'Shop Floor B', 1.0),
    ('WELD_01',  'Welding Station 1', 'Shop Floor C', 2.0)
ON CONFLICT DO NOTHING;

INSERT INTO shifts (shift_name, start_time, end_time, planned_time) VALUES
    ('Morning', '06:00', '14:00', 480),
    ('Evening', '14:00', '22:00', 480),
    ('Night',   '22:00', '06:00', 480)
ON CONFLICT DO NOTHING;

INSERT INTO production_models (model_name, machine_id, target_qty) VALUES
    ('Model-A', 'PRESS_01', 500),
    ('Model-B', 'PRESS_01', 300),
    ('Model-A', 'PRESS_02', 500),
    ('Model-X', 'LATHE_01', 200)
ON CONFLICT DO NOTHING;
