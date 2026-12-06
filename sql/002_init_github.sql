-- TP1 : squelette de la table de staging pour l'API GitHub (issues)
-- A executer depuis la connexion oracle-free-staging (F5)

CREATE TABLE github_issues_raw (
    id            NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    source        VARCHAR2(100)  NOT NULL,
    endpoint      VARCHAR2(500)  NOT NULL,
    external_id   VARCHAR2(200)  NOT NULL,
    ingested_at   TIMESTAMP WITH TIME ZONE DEFAULT SYSTIMESTAMP NOT NULL,
    run_id        VARCHAR2(100)  NOT NULL,
    payload       JSON           NOT NULL,
    payload_hash  VARCHAR2(64)   NOT NULL,
    CONSTRAINT uq_github_issues_raw UNIQUE (source, external_id, payload_hash)
);

COMMENT ON TABLE  github_issues_raw              IS 'Issues GitHub brutes, telles que renvoyees par l''API';
COMMENT ON COLUMN github_issues_raw.id           IS 'Identifiant technique de la ligne';
COMMENT ON COLUMN github_issues_raw.source       IS 'Nom de l''API source';
COMMENT ON COLUMN github_issues_raw.endpoint     IS 'URL appelee, sans cle ni secret';
COMMENT ON COLUMN github_issues_raw.external_id  IS 'Identifiant de l''issue dans l''API (champ id)';
COMMENT ON COLUMN github_issues_raw.ingested_at  IS 'Date d''arrivee de la ligne, remplie par la base';
COMMENT ON COLUMN github_issues_raw.run_id       IS 'Identifiant de l''execution du script';
COMMENT ON COLUMN github_issues_raw.payload      IS 'Objet JSON brut renvoye par l''API, sans transformation';
COMMENT ON COLUMN github_issues_raw.payload_hash IS 'SHA-256 du payload, pour detecter les doublons';
