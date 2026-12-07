-- sample_e3_hist.sql - Fixture de historico (somente leitura) para o Diagnostico E3
-- Exemplo 02 - Diagnostico Elipse E3 (read-only)
-- Este arquivo e texto puro (SQL); o SQLite de demonstracao e criado em memoria em runtime.

CREATE TABLE HistoricoAlarmes (
    Timestamp DATETIME,
    Tag TEXT,
    Valor REAL,
    Qualidade TEXT,
    Nivel TEXT,
    Prioridade INTEGER
);

CREATE TABLE HistoricoTags (
    Tag TEXT,
    Timestamp DATETIME,
    Valor REAL,
    Qualidade TEXT
);

INSERT INTO HistoricoAlarmes (Timestamp, Tag, Valor, Qualidade, Nivel, Prioridade) VALUES
    ('2026-12-06 08:12:00', 'Bomba01.FalhaRetorno', 1.0, 'BAD', 'H', 2),
    ('2026-12-06 08:40:00', 'Tanque01_NivelPV', 92.0, 'GOOD', 'HH', 1);

INSERT INTO HistoricoTags (Tag, Timestamp, Valor, Qualidade) VALUES
    ('Bomba01.Ligada', '2026-12-06 08:10:00', 0.0, 'GOOD'),
    ('Bomba01.RetornoMarcha', '2026-12-06 08:11:00', 0.0, 'GOOD');
