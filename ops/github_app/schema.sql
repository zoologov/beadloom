-- Disposable single-PR installation. Login secrets are generated at startup.
REVOKE ALL ON DATABASE lab FROM public;
REVOKE CREATE ON SCHEMA public FROM public;
GRANT CONNECT ON DATABASE lab TO receiver, evidence, verifier, publisher, gate, integration, probe, forge;
CREATE TABLE deliveries (
    id text PRIMARY KEY, digest text NOT NULL, received_at timestamptz NOT NULL DEFAULT now()
);
CREATE TABLE objects (
    generation bigint NOT NULL, kind text NOT NULL CHECK (kind IN ('certificate','current')),
    digest text NOT NULL, PRIMARY KEY (generation, kind)
);
CREATE TABLE registry (
    id int PRIMARY KEY CHECK (id = 1), generation bigint NOT NULL, active boolean NOT NULL
);
INSERT INTO registry VALUES (1, 0, false);
CREATE TABLE decisions (
    generation bigint PRIMARY KEY, receipt text NOT NULL, ticket jsonb NOT NULL,
    payload jsonb NOT NULL, created_at timestamptz NOT NULL DEFAULT now()
);
CREATE TABLE sent (
    generation bigint PRIMARY KEY, run_id bigint NOT NULL, receipt text NOT NULL, confirmed_at timestamptz NOT NULL DEFAULT now()
);
CREATE TABLE merges (
    generation bigint PRIMARY KEY, receipt text NOT NULL, commit_sha text NOT NULL UNIQUE
);
CREATE TABLE audit (
    actor text NOT NULL DEFAULT current_user, event text NOT NULL,
    generation bigint NOT NULL, observed_at timestamptz NOT NULL DEFAULT now()
);
GRANT INSERT(event,generation) ON audit TO receiver, evidence, verifier, publisher, gate, integration;
GRANT SELECT, INSERT ON deliveries TO receiver;
GRANT SELECT, INSERT ON objects TO evidence;
GRANT UPDATE (generation, active) ON registry TO evidence;
GRANT SELECT ON registry TO evidence, verifier, publisher, gate, integration, probe;
GRANT SELECT ON registry, sent TO forge;
GRANT SELECT ON deliveries TO evidence, verifier, probe;
GRANT SELECT ON objects TO verifier, integration;
GRANT INSERT ON decisions TO verifier;
GRANT SELECT ON decisions TO verifier, publisher, integration;
GRANT SELECT (generation,receipt,ticket) ON decisions TO gate;
GRANT SELECT (generation,receipt,ticket) ON decisions TO probe;
GRANT SELECT, INSERT ON sent TO publisher;
GRANT SELECT ON sent TO gate, integration, probe;
GRANT SELECT, INSERT ON merges TO integration;
GRANT SELECT ON merges, audit TO probe;
