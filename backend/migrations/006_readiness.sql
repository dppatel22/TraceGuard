CREATE TABLE compliance_requirement (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    requirement_key text NOT NULL,
    revision integer NOT NULL CHECK (revision > 0),
    title text NOT NULL,
    criterion text NOT NULL,
    check_code text NOT NULL CHECK (check_code IN ('products','batch_fields','movement_evidence','recipient_trace')),
    applicability text NOT NULL CHECK (applicability IN ('all','serialized_only')),
    source text NOT NULL,
    source_passage text,
    source_version text,
    effective_date date,
    phase text,
    remediation text NOT NULL,
    UNIQUE (requirement_key, revision),
    CHECK (phase IS NULL OR (source_passage IS NOT NULL AND source_version IS NOT NULL AND effective_date IS NOT NULL))
);
CREATE TABLE compliance_assessment (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    organisation_id uuid NOT NULL,
    requirement_id uuid NOT NULL REFERENCES compliance_requirement,
    assessed_by uuid NOT NULL,
    assessed_at timestamptz NOT NULL DEFAULT now(),
    status text NOT NULL CHECK (status IN ('satisfied','not_satisfied','not_evaluated','not_applicable')),
    evidence jsonb NOT NULL,
    FOREIGN KEY (organisation_id, assessed_by) REFERENCES app_user (organisation_id, id)
);
CREATE INDEX assessment_history ON compliance_assessment (organisation_id, requirement_id, assessed_at DESC);
CREATE TRIGGER requirement_append_only BEFORE UPDATE OR DELETE OR TRUNCATE ON compliance_requirement
FOR EACH STATEMENT EXECUTE FUNCTION reject_audit_mutation();
CREATE TRIGGER assessment_append_only BEFORE UPDATE OR DELETE OR TRUNCATE ON compliance_assessment
FOR EACH STATEMENT EXECUTE FUNCTION reject_audit_mutation();

INSERT INTO compliance_requirement
    (requirement_key, revision, title, criterion, check_code, applicability, source, remediation)
VALUES
    ('product-identification', 1, 'Product identifiers', 'Product records include structurally valid GS1-aligned identifier fields.',
     'products', 'all', 'TraceGuard system analysis and design §4.2 (illustrative)', 'Review missing or invalid product identifier fields.'),
    ('batch-identification', 1, 'Batch and pack fields', 'Batch and expiry data are present, with a serial for each pack where serialization applies.',
     'batch_fields', 'all', 'TraceGuard system analysis and design §4.2 (illustrative)', 'Complete batch fields and register missing pack serials.'),
    ('custody-evidence', 1, 'Dispatch and receipt evidence', 'Recorded dispatches and receipts retain product, location and event time.',
     'movement_evidence', 'all', 'TraceGuard system analysis and design §4.2 (illustrative)', 'Review the dispatch and receipt records and their evidence.'),
    ('recipient-trace', 1, 'Recipient trace', 'An affected batch can be traced to recorded recipients.',
     'recipient_trace', 'all', 'TraceGuard system analysis and design §4.2 (illustrative)', 'Confirm the recipient and record a matching receipt where appropriate.');
