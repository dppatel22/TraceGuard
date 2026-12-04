CREATE TABLE organisation (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    name text NOT NULL
);
CREATE TABLE app_user (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    organisation_id uuid NOT NULL REFERENCES organisation,
    username text NOT NULL UNIQUE,
    password_hash text NOT NULL,
    role text NOT NULL CHECK (role IN ('admin', 'warehouse', 'quality', 'compliance', 'auditor')),
    active boolean NOT NULL DEFAULT true,
    UNIQUE (organisation_id, id)
);
CREATE TABLE auth_session (
    token_hash text PRIMARY KEY,
    user_id uuid NOT NULL REFERENCES app_user,
    expires_at timestamptz NOT NULL
);
CREATE TABLE login_limit (
    bucket text PRIMARY KEY,
    started_at timestamptz NOT NULL DEFAULT now(),
    attempts integer NOT NULL DEFAULT 0
);
CREATE TABLE audit_entry (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    organisation_id uuid NOT NULL,
    actor_id uuid NOT NULL,
    action text NOT NULL,
    occurred_at timestamptz NOT NULL DEFAULT now(),
    record_ref uuid NOT NULL,
    details jsonb NOT NULL DEFAULT '{}',
    FOREIGN KEY (organisation_id, actor_id) REFERENCES app_user (organisation_id, id)
);
CREATE FUNCTION reject_audit_mutation() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    RAISE EXCEPTION 'Audit entries are append-only';
END;
$$;
CREATE TRIGGER audit_append_only BEFORE UPDATE OR DELETE OR TRUNCATE ON audit_entry
FOR EACH STATEMENT EXECUTE FUNCTION reject_audit_mutation();
