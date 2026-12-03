-- DDL da camada gold. Roda antes das cargas: as tabelas precisam existir
-- (e a dim_serie/dim_calendario vir antes da fato por causa das FKs).

CREATE TABLE IF NOT EXISTS BCB_DIM_SERIE (
    codigo_serie  TEXT PRIMARY KEY,
    nome_serie    TEXT NOT NULL,
    unidade       TEXT,
    periodicidade TEXT
);

CREATE TABLE IF NOT EXISTS BCB_DIM_CALENDARIO (
    data_referencia TEXT PRIMARY KEY,
    trimestre       INTEGER,
    semestre        INTEGER,
    ano             INTEGER,
    fim_de_semana   INTEGER
);

CREATE TABLE IF NOT EXISTS BCB_FATO_ECONOMIC (
    codigo_serie    TEXT NOT NULL,
    data_referencia TEXT NOT NULL,
    valor           REAL NOT NULL,
    PRIMARY KEY (codigo_serie, data_referencia),
    FOREIGN KEY (codigo_serie)    REFERENCES BCB_DIM_SERIE (codigo_serie),
    FOREIGN KEY (data_referencia) REFERENCES BCB_DIM_CALENDARIO (data_referencia)
);
