-- Migração inicial para autenticação e isolamento de dados por usuário.
-- Os registros antigos permanecem com usuario_id NULL até o primeiro cadastro.
-- No cadastro inicial, o backend deverá vincular esses registros à primeira conta.

BEGIN;

CREATE TABLE usuarios (
    id BIGSERIAL PRIMARY KEY,
    nome VARCHAR(100) NOT NULL,
    email VARCHAR(255) NOT NULL,
    senha_hash TEXT NOT NULL,
    criado_em TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT uq_usuarios_email UNIQUE (email),
    CONSTRAINT ck_usuarios_nome_nao_vazio CHECK (BTRIM(nome) <> ''),
    CONSTRAINT ck_usuarios_email_nao_vazio CHECK (BTRIM(email) <> '')
);

ALTER TABLE estudos
    ADD COLUMN usuario_id BIGINT;

ALTER TABLE estudos
    ADD CONSTRAINT fk_estudos_usuario
    FOREIGN KEY (usuario_id) REFERENCES usuarios(id) ON DELETE CASCADE;

CREATE INDEX idx_estudos_usuario_data
    ON estudos (usuario_id, data DESC, id DESC);

ALTER TABLE metas
    ADD COLUMN usuario_id BIGINT;

ALTER TABLE metas
    ADD CONSTRAINT fk_metas_usuario
    FOREIGN KEY (usuario_id) REFERENCES usuarios(id) ON DELETE CASCADE;

DROP INDEX IF EXISTS uq_metas_geral_periodo;
DROP INDEX IF EXISTS uq_metas_materia_periodo;

CREATE UNIQUE INDEX uq_metas_geral_usuario_periodo
    ON metas (usuario_id, data_inicio, data_fim)
    WHERE tipo = 'geral';

CREATE UNIQUE INDEX uq_metas_materia_usuario_periodo
    ON metas (usuario_id, LOWER(BTRIM(materia)), data_inicio, data_fim)
    WHERE tipo = 'materia';

CREATE INDEX idx_metas_usuario
    ON metas (usuario_id);

COMMIT;

-- IMPORTANTE:
-- Não tornar usuario_id NOT NULL nesta etapa. Isso só deve ocorrer depois
-- de os dados legados serem associados à primeira conta criada.
