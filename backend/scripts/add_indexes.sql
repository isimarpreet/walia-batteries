-- Indexes for foreign keys and the columns the API filters/sorts on.
-- Base.metadata.create_all() does not add indexes to existing tables, so run
-- this once against the existing database (e.g. in the Supabase SQL editor).
CREATE INDEX IF NOT EXISTS ix_customers_created_at        ON customers (created_at);
CREATE INDEX IF NOT EXISTS ix_battery_models_brand_id     ON battery_models (brand_id);
CREATE INDEX IF NOT EXISTS ix_batteries_customer_id       ON batteries (customer_id);
CREATE INDEX IF NOT EXISTS ix_batteries_brand_id          ON batteries (brand_id);
CREATE INDEX IF NOT EXISTS ix_batteries_model_id          ON batteries (model_id);
CREATE INDEX IF NOT EXISTS ix_batteries_created_at        ON batteries (created_at);
CREATE INDEX IF NOT EXISTS ix_batteries_serial_lower      ON batteries (lower(serial_number));
CREATE INDEX IF NOT EXISTS ix_claims_customer_id          ON claims (customer_id);
CREATE INDEX IF NOT EXISTS ix_claims_faulty_battery_id    ON claims (faulty_battery_id);
CREATE INDEX IF NOT EXISTS ix_claims_status               ON claims (status);
CREATE INDEX IF NOT EXISTS ix_claims_created_at           ON claims (created_at);
