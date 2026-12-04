CREATE TABLE product (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    organisation_id uuid NOT NULL REFERENCES organisation,
    gtin text NOT NULL,
    name text NOT NULL,
    pack_unit text NOT NULL,
    UNIQUE (organisation_id, id),
    UNIQUE (organisation_id, gtin)
);

CREATE TABLE trading_party (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    organisation_id uuid NOT NULL REFERENCES organisation,
    name text NOT NULL,
    party_type text NOT NULL CHECK (party_type IN ('manufacturer','distributor','pharmacy')),
    UNIQUE (organisation_id, id)
);

CREATE TABLE location (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    organisation_id uuid NOT NULL,
    party_id uuid NOT NULL,
    name text NOT NULL,
    gln text NOT NULL,
    FOREIGN KEY (organisation_id, party_id) REFERENCES trading_party (organisation_id, id),
    UNIQUE (organisation_id, id),
    UNIQUE (organisation_id, gln)
);

CREATE TABLE batch (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    organisation_id uuid NOT NULL,
    product_id uuid NOT NULL,
    source_location_id uuid NOT NULL,
    lot text NOT NULL,
    expiry_date date NOT NULL,
    recorded_pack_quantity integer NOT NULL CHECK (recorded_pack_quantity > 0),
    mode text NOT NULL CHECK (mode IN ('serialized','batch_only')),
    FOREIGN KEY (organisation_id, product_id) REFERENCES product (organisation_id, id),
    FOREIGN KEY (organisation_id, source_location_id) REFERENCES location (organisation_id, id),
    UNIQUE (organisation_id, id),
    UNIQUE (organisation_id, product_id, id),
    UNIQUE (organisation_id, product_id, lot)
);

CREATE TABLE pack_serial (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    organisation_id uuid NOT NULL,
    product_id uuid NOT NULL,
    batch_id uuid NOT NULL,
    serial text NOT NULL,
    FOREIGN KEY (organisation_id, product_id, batch_id) REFERENCES batch (organisation_id, product_id, id),
    UNIQUE (organisation_id, id),
    UNIQUE (organisation_id, product_id, serial)
);

CREATE SEQUENCE test_sscc_sequence MAXVALUE 99999999999;
CREATE TABLE logistics_label (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    organisation_id uuid NOT NULL REFERENCES organisation,
    sscc text NOT NULL UNIQUE
);
