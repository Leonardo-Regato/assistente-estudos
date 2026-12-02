CREATE TABLE estudos (
    id SERIAL PRIMARY KEY,
    materia VARCHAR(100) NOT NULL,
    minutos INTEGER NOT NULL CHECK (minutos > 0),
    data DATE NOT NULL DEFAULT CURRENT_DATE,
    observacao TEXT,
    criado_em TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE TABLE metas (
    id SERIAL PRIMARY KEY,
    tipo VARCHAR(10) NOT NULL
        CHECK (tipo IN ('geral', 'materia')),
    nome VARCHAR(100),
    materia VARCHAR(100),
    minutos_meta INTEGER NOT NULL
        CHECK (minutos_meta > 0),
    data_inicio DATE NOT NULL,
    data_fim DATE NOT NULL,
    arquivada BOOLEAN NOT NULL DEFAULT FALSE,
    criado_em TIMESTAMP NOT NULL DEFAULT NOW(),

    CHECK (data_fim >= data_inicio),

    CHECK (
        (
            tipo = 'geral'
            AND nome IS NOT NULL
            AND BTRIM(nome) <> ''
            AND materia IS NULL
        )
        OR
        (
            tipo = 'materia'
            AND nome IS NULL
            AND materia IS NOT NULL
            AND BTRIM(materia) <> ''
        )
    )
);

CREATE UNIQUE INDEX uq_metas_geral_periodo
ON metas (data_inicio, data_fim)
WHERE tipo = 'geral';

CREATE UNIQUE INDEX uq_metas_materia_periodo
ON metas (LOWER(BTRIM(materia)), data_inicio, data_fim)
WHERE tipo = 'materia';