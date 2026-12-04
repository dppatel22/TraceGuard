CREATE INDEX audit_by_organisation ON audit_entry (organisation_id, occurred_at DESC, id DESC);
