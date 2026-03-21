-- =============================================================================
-- TravelLog PostgreSQL Schema
-- =============================================================================

-- Enable UUID generation (PostgreSQL 13+)
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- =============================================================================
-- CURRENCIES
-- =============================================================================
CREATE TABLE currencies (
    code        VARCHAR(10) PRIMARY KEY,
    name        VARCHAR(100) NOT NULL,
    symbol      VARCHAR(10)  NOT NULL,
    type        VARCHAR(20)  NOT NULL CHECK (type IN ('fiat', 'stablecoin')),
    is_active   BOOLEAN      NOT NULL DEFAULT TRUE,
    -- For stablecoins: which fiat currency they are pegged to (e.g. USDC -> USD)
    peg_to      VARCHAR(10)  REFERENCES currencies(code)
);

-- Seed: all supported currencies
INSERT INTO currencies (code, name, symbol, type, is_active, peg_to) VALUES
    ('BRL',  'Brazilian Real', 'R$',   'fiat',        TRUE, NULL),
    ('EUR',  'Euro',           '€',    'fiat',        TRUE, NULL),
    ('USD',  'US Dollar',      '$',    'fiat',        TRUE, NULL),
    ('USDC', 'USD Coin',       'USDC', 'stablecoin',  TRUE, 'USD'),
    ('USDT', 'Tether',         'USDT', 'stablecoin',  TRUE, 'USD');

-- =============================================================================
-- EXCHANGE RATES (cache table)
-- =============================================================================
-- We NEVER call the external API on every request. Rates are fetched once and
-- cached here. The service checks fetched_at and only refreshes when stale.
CREATE TABLE exchange_rates (
    id              SERIAL      PRIMARY KEY,
    base_currency   VARCHAR(10) NOT NULL REFERENCES currencies(code),
    target_currency VARCHAR(10) NOT NULL REFERENCES currencies(code),
    rate            NUMERIC(20, 10) NOT NULL,
    source          VARCHAR(50),               -- e.g. 'open.er-api.com'
    fetched_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (base_currency, target_currency)    -- one row per pair, upserted on refresh
);

-- =============================================================================
-- TRIPS
-- =============================================================================
CREATE TABLE trips (
    id                  UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    name                VARCHAR(255) NOT NULL,
    description         TEXT,
    start_date          DATE         NOT NULL,
    end_date            DATE         NOT NULL,
    total_budget        NUMERIC(15, 2) NOT NULL,
    base_currency_code  VARCHAR(10)  NOT NULL REFERENCES currencies(code),
    created_at          TIMESTAMPTZ  NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ  NOT NULL DEFAULT NOW()
);

-- =============================================================================
-- DESTINATIONS
-- =============================================================================
CREATE TABLE destinations (
    id                      UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    trip_id                 UUID        NOT NULL REFERENCES trips(id) ON DELETE CASCADE,
    city                    VARCHAR(255) NOT NULL,
    country                 VARCHAR(255) NOT NULL,
    arrival_date            DATE         NOT NULL,
    departure_date          DATE         NOT NULL,
    accommodation_name      VARCHAR(255),
    accommodation_address   TEXT,
    -- transport_type: how you got TO this city (flight, train, bus, car, ferry, other)
    transport_type          VARCHAR(100),
    notes                   TEXT,
    -- status drives the visual indicator on the timeline
    status                  VARCHAR(20)  NOT NULL DEFAULT 'upcoming'
                                CHECK (status IN ('upcoming', 'current', 'completed')),
    sort_order              INTEGER      NOT NULL DEFAULT 0,
    created_at              TIMESTAMPTZ  NOT NULL DEFAULT NOW()
);

-- =============================================================================
-- ACTIVITIES
-- =============================================================================
CREATE TABLE activities (
    id              UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    destination_id  UUID        NOT NULL REFERENCES destinations(id) ON DELETE CASCADE,
    name            VARCHAR(255) NOT NULL,
    activity_date   DATE,
    activity_time   TIME,
    description     TEXT,
    estimated_cost  NUMERIC(15, 2),
    currency_code   VARCHAR(10)  REFERENCES currencies(code),
    created_at      TIMESTAMPTZ  NOT NULL DEFAULT NOW()
);

-- =============================================================================
-- EXPENSE CATEGORIES
-- =============================================================================
CREATE TABLE expense_categories (
    id          SERIAL       PRIMARY KEY,
    name        VARCHAR(100) NOT NULL,
    icon        VARCHAR(50),   -- emoji
    color       VARCHAR(20),   -- hex color for charts
    is_default  BOOLEAN      NOT NULL DEFAULT TRUE
);

-- Seed: default categories matching the app design
INSERT INTO expense_categories (name, icon, color, is_default) VALUES
    ('Food',          '🍽️', '#f59e0b', TRUE),
    ('Transport',     '🚌', '#3b82f6', TRUE),
    ('Accommodation', '🏨', '#8b5cf6', TRUE),
    ('Activities',    '🎭', '#10b981', TRUE),
    ('Shopping',      '🛍️', '#f43f5e', TRUE),
    ('Emergency',     '💊', '#ef4444', TRUE),
    ('Flights',       '✈️', '#0ea5e9', TRUE);

-- =============================================================================
-- EXPENSES
-- =============================================================================
CREATE TABLE expenses (
    id                  UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    trip_id             UUID        NOT NULL REFERENCES trips(id) ON DELETE CASCADE,
    -- destination_id is nullable: some expenses are trip-level (e.g. travel insurance)
    destination_id      UUID        REFERENCES destinations(id) ON DELETE SET NULL,
    category_id         INTEGER     NOT NULL REFERENCES expense_categories(id),
    amount              NUMERIC(15, 2) NOT NULL,
    currency_code       VARCHAR(10)  NOT NULL REFERENCES currencies(code),
    -- amount_in_base: converted at time of logging (stored for historical accuracy)
    amount_in_base      NUMERIC(15, 2) NOT NULL,
    -- exchange_rate_used: the rate applied at time of logging (auditable)
    exchange_rate_used  NUMERIC(20, 10),
    description         TEXT,
    expense_date        DATE         NOT NULL,
    receipt_url         TEXT,
    created_at          TIMESTAMPTZ  NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ  NOT NULL DEFAULT NOW()
);

-- =============================================================================
-- TRIP CURRENCY SETTINGS
-- =============================================================================
-- Per-trip configuration for currency behavior.
-- custom_usdc_rate / custom_usdt_rate: override the 1:1 USD peg if needed.
CREATE TABLE trip_currency_settings (
    trip_id             UUID        PRIMARY KEY REFERENCES trips(id) ON DELETE CASCADE,
    base_currency_code  VARCHAR(10)  NOT NULL REFERENCES currencies(code),
    auto_convert        BOOLEAN      NOT NULL DEFAULT TRUE,
    custom_usdc_rate    NUMERIC(20, 10),   -- NULL = use 1:1 USD peg
    custom_usdt_rate    NUMERIC(20, 10)    -- NULL = use 1:1 USD peg
);

-- =============================================================================
-- DAILY SUMMARIES (VIEW)
-- =============================================================================
-- Aggregates expenses per day per destination. Used for the timeline chart.
-- This is a VIEW so it always reflects current data without denormalization.
CREATE OR REPLACE VIEW daily_summaries AS
SELECT
    e.trip_id,
    e.destination_id,
    e.expense_date,
    SUM(e.amount_in_base)                                           AS total_in_base,
    -- JSON object: { "Food": 45.00, "Transport": 12.50, ... }
    jsonb_object_agg(ec.name, cat_totals.cat_total)                 AS total_by_category
FROM expenses e
JOIN expense_categories ec ON e.category_id = ec.id
JOIN (
    SELECT
        trip_id,
        expense_date,
        destination_id,
        category_id,
        SUM(amount_in_base) AS cat_total
    FROM expenses
    GROUP BY trip_id, expense_date, destination_id, category_id
) cat_totals
    ON  cat_totals.trip_id        = e.trip_id
    AND cat_totals.expense_date   = e.expense_date
    AND cat_totals.destination_id IS NOT DISTINCT FROM e.destination_id
    AND cat_totals.category_id    = e.category_id
GROUP BY e.trip_id, e.destination_id, e.expense_date;

-- =============================================================================
-- INDEXES
-- =============================================================================
CREATE INDEX idx_destinations_trip_id    ON destinations(trip_id);
CREATE INDEX idx_activities_dest_id      ON activities(destination_id);
CREATE INDEX idx_expenses_trip_id        ON expenses(trip_id);
CREATE INDEX idx_expenses_destination_id ON expenses(destination_id);
CREATE INDEX idx_expenses_date           ON expenses(expense_date);
CREATE INDEX idx_exchange_rates_pair     ON exchange_rates(base_currency, target_currency);

-- =============================================================================
-- updated_at auto-update trigger
-- =============================================================================
CREATE OR REPLACE FUNCTION update_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trips_updated_at
    BEFORE UPDATE ON trips
    FOR EACH ROW EXECUTE FUNCTION update_updated_at();

CREATE TRIGGER expenses_updated_at
    BEFORE UPDATE ON expenses
    FOR EACH ROW EXECUTE FUNCTION update_updated_at();
