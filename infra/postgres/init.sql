-- infra/postgres/init.sql — runs as superuser "postgres" in database "doctorz_ai"
-- DEV-ONLY passwords below. M10 sets production passwords from .env.prod.
\set ON_ERROR_STOP on

CREATE EXTENSION IF NOT EXISTS pgcrypto;   -- gen_random_uuid(), digest()
CREATE EXTENSION IF NOT EXISTS vector;     -- pgvector (RAG, semantic cache)
CREATE EXTENSION IF NOT EXISTS pg_trgm;    -- fuzzy text search

REVOKE ALL ON DATABASE doctorz_ai FROM PUBLIC;
REVOKE CREATE ON SCHEMA public FROM PUBLIC;                                                                                                                                                                                                                                                                                                               

-- Owner of all service schemas. Only Alembic migrations log in as this role.
CREATE ROLE doctorz_migrator LOGIN PASSWORD 'migrator_dev';
GRANT CONNECT ON DATABASE doctorz_ai TO doctorz_migrator;

DO $$
DECLARE
  svc  text;
  role text;
BEGIN
  FOREACH svc IN ARRAY ARRAY['identity','patient','care','ai','knowledge',
                             'ml','document','notification','audit'] LOOP
    role := svc || '_app';
    EXECUTE format('CREATE ROLE %I LOGIN PASSWORD %L
                    NOSUPERUSER NOCREATEDB NOCREATEROLE NOBYPASSRLS', role, role || '_dev');
    EXECUTE format('CREATE SCHEMA %I AUTHORIZATION doctorz_migrator', svc);
    EXECUTE format('GRANT CONNECT ON DATABASE doctorz_ai TO %I', role);
    EXECUTE format('GRANT USAGE ON SCHEMA %I TO %I', svc, role);     -- use, NOT create
    EXECUTE format('ALTER ROLE %I SET search_path = %I, public', role, svc);

    IF svc = 'audit' THEN   -- audit is append-only: never UPDATE/DELETE
      EXECUTE format('ALTER DEFAULT PRIVILEGES FOR ROLE doctorz_migrator IN SCHEMA %I
                      GRANT SELECT, INSERT ON TABLES TO %I', svc, role);
    ELSE
      EXECUTE format('ALTER DEFAULT PRIVILEGES FOR ROLE doctorz_migrator IN SCHEMA %I
                      GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO %I', svc, role);
    END IF;
    EXECUTE format('ALTER DEFAULT PRIVILEGES FOR ROLE doctorz_migrator IN SCHEMA %I
                    GRANT USAGE, SELECT ON SEQUENCES TO %I', svc, role);
  END LOOP;
END $$;

-- Keycloak gets its own database now, so M2 does not need a volume reset.
CREATE ROLE keycloak LOGIN PASSWORD 'keycloak_dev';
CREATE DATABASE keycloak OWNER keycloak;