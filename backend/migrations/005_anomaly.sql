CREATE TABLE anomaly_score (
    organisation_id uuid NOT NULL,
    event_id uuid NOT NULL,
    model_version text NOT NULL,
    score double precision NOT NULL,
    flagged boolean NOT NULL,
    features jsonb NOT NULL,
    scored_at timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (organisation_id, event_id, model_version),
    FOREIGN KEY (organisation_id, event_id) REFERENCES custody_event (organisation_id, id)
);
CREATE TABLE anomaly_alert (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    organisation_id uuid NOT NULL,
    event_id uuid NOT NULL,
    model_version text NOT NULL,
    review_outcome text,
    review_reason text,
    reviewed_by uuid,
    reviewed_at timestamptz,
    UNIQUE (organisation_id, event_id, model_version),
    FOREIGN KEY (organisation_id, event_id, model_version) REFERENCES anomaly_score,
    FOREIGN KEY (organisation_id, reviewed_by) REFERENCES app_user (organisation_id, id)
);
CREATE INDEX anomaly_alert_org ON anomaly_alert (organisation_id, id);
