CREATE TABLE recall_case (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    organisation_id uuid NOT NULL,
    batch_id uuid NOT NULL,
    case_type text NOT NULL CHECK (case_type IN ('recall','quarantine')),
    reason text NOT NULL,
    status text NOT NULL DEFAULT 'open' CHECK (status IN ('open','closed')),
    opened_by uuid NOT NULL,
    opened_at timestamptz NOT NULL DEFAULT now(),
    closed_by uuid,
    closed_at timestamptz,
    closure_note text,
    trace_evidence jsonb NOT NULL,
    UNIQUE (organisation_id, id),
    FOREIGN KEY (organisation_id, batch_id) REFERENCES batch (organisation_id, id),
    FOREIGN KEY (organisation_id, opened_by) REFERENCES app_user (organisation_id, id),
    FOREIGN KEY (organisation_id, closed_by) REFERENCES app_user (organisation_id, id),
    CHECK ((status = 'closed') = (closure_note IS NOT NULL AND closed_by IS NOT NULL AND closed_at IS NOT NULL))
);
CREATE TABLE case_serial (
    organisation_id uuid NOT NULL,
    case_id uuid NOT NULL,
    serial_id uuid NOT NULL,
    PRIMARY KEY (case_id, serial_id),
    FOREIGN KEY (organisation_id, case_id) REFERENCES recall_case (organisation_id, id),
    FOREIGN KEY (organisation_id, serial_id) REFERENCES pack_serial (organisation_id, id)
);
CREATE INDEX recall_case_org ON recall_case (organisation_id, opened_at);
