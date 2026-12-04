CREATE TABLE movement (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    organisation_id uuid NOT NULL,
    batch_id uuid NOT NULL,
    from_location_id uuid NOT NULL,
    to_location_id uuid NOT NULL,
    dispatch_id uuid,
    pack_quantity integer NOT NULL CHECK (pack_quantity > 0),
    mode text NOT NULL CHECK (mode IN ('serialized','batch_only')),
    FOREIGN KEY (organisation_id, batch_id) REFERENCES batch (organisation_id, id),
    FOREIGN KEY (organisation_id, from_location_id) REFERENCES location (organisation_id, id),
    FOREIGN KEY (organisation_id, to_location_id) REFERENCES location (organisation_id, id),
    UNIQUE (organisation_id, id),
    FOREIGN KEY (organisation_id, dispatch_id) REFERENCES movement (organisation_id, id),
    CHECK (from_location_id <> to_location_id)
);
CREATE TABLE movement_serial (
    organisation_id uuid NOT NULL,
    movement_id uuid NOT NULL,
    pack_serial_id uuid NOT NULL,
    PRIMARY KEY (movement_id, pack_serial_id),
    FOREIGN KEY (organisation_id, movement_id) REFERENCES movement (organisation_id, id),
    FOREIGN KEY (organisation_id, pack_serial_id) REFERENCES pack_serial (organisation_id, id)
);
CREATE TABLE custody_event (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    sequence bigint GENERATED ALWAYS AS IDENTITY UNIQUE,
    organisation_id uuid NOT NULL,
    movement_id uuid NOT NULL,
    actor_id uuid NOT NULL,
    event_type text NOT NULL CHECK (event_type IN ('dispatch','receipt','reversal')),
    occurred_at timestamptz NOT NULL,
    recorded_at timestamptz NOT NULL DEFAULT now(),
    reverses_event_id uuid UNIQUE,
    reason text,
    request_id uuid NOT NULL,
    request_hash text NOT NULL,
    UNIQUE (organisation_id, request_id),
    UNIQUE (organisation_id, id),
    FOREIGN KEY (organisation_id, movement_id) REFERENCES movement (organisation_id, id),
    FOREIGN KEY (organisation_id, actor_id) REFERENCES app_user (organisation_id, id),
    FOREIGN KEY (organisation_id, reverses_event_id) REFERENCES custody_event (organisation_id, id),
    CHECK ((event_type = 'reversal') = (reverses_event_id IS NOT NULL AND reason IS NOT NULL))
);
CREATE UNIQUE INDEX initial_custody_event ON custody_event (movement_id) WHERE event_type <> 'reversal';
CREATE INDEX movement_by_batch ON movement (organisation_id, batch_id);
CREATE TABLE rule_finding (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    organisation_id uuid NOT NULL,
    actor_id uuid NOT NULL,
    event_id uuid,
    attempt_ref uuid,
    rule_code text NOT NULL,
    evidence jsonb NOT NULL,
    occurred_at timestamptz NOT NULL DEFAULT now(),
    FOREIGN KEY (organisation_id, actor_id) REFERENCES app_user (organisation_id, id),
    FOREIGN KEY (organisation_id, event_id) REFERENCES custody_event (organisation_id, id),
    CHECK ((event_id IS NULL) <> (attempt_ref IS NULL))
);
CREATE INDEX finding_by_org ON rule_finding (organisation_id, occurred_at);
CREATE TRIGGER movement_append_only BEFORE UPDATE OR DELETE OR TRUNCATE ON movement
FOR EACH STATEMENT EXECUTE FUNCTION reject_audit_mutation();
CREATE TRIGGER movement_serial_append_only BEFORE UPDATE OR DELETE OR TRUNCATE ON movement_serial
FOR EACH STATEMENT EXECUTE FUNCTION reject_audit_mutation();
CREATE TRIGGER custody_event_append_only BEFORE UPDATE OR DELETE OR TRUNCATE ON custody_event
FOR EACH STATEMENT EXECUTE FUNCTION reject_audit_mutation();
