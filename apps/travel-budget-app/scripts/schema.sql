CREATE TYPE currency_code AS ENUM ('EUR', 'USD', 'BRL');
CREATE TYPE expense_category AS ENUM ('food', 'transport', 'tickets', 'extras', 'accommodation');
CREATE TYPE reflection_mood AS ENUM ('grateful', 'tired', 'inspired', 'peaceful', 'mixed');

CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) NOT NULL UNIQUE,
    full_name VARCHAR(255) NOT NULL,
    home_currency currency_code NOT NULL DEFAULT 'EUR',
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE TABLE trips (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    name VARCHAR(255) NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    base_currency currency_code NOT NULL DEFAULT 'EUR',
    total_budget NUMERIC(12,2) NOT NULL,
    notes TEXT,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE TABLE expenses (
    id SERIAL PRIMARY KEY,
    trip_id INTEGER NOT NULL REFERENCES trips(id) ON DELETE CASCADE,
    expense_date DATE NOT NULL,
    city VARCHAR(120) NOT NULL,
    country VARCHAR(120) NOT NULL,
    category expense_category NOT NULL,
    description VARCHAR(255) NOT NULL,
    amount_original NUMERIC(12,2) NOT NULL,
    currency_original currency_code NOT NULL,
    fx_rate_to_eur NUMERIC(12,6) NOT NULL,
    amount_eur NUMERIC(12,2) NOT NULL,
    payment_source VARCHAR(120),
    is_fixed_cost BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE TABLE itinerary_days (
    id SERIAL PRIMARY KEY,
    trip_id INTEGER NOT NULL REFERENCES trips(id) ON DELETE CASCADE,
    day_date DATE NOT NULL,
    city VARCHAR(120) NOT NULL,
    country VARCHAR(120) NOT NULL,
    lodging VARCHAR(255),
    transit_notes TEXT,
    spiritual_reflection TEXT,
    prayer_notes TEXT,
    church_visited VARCHAR(255),
    mood reflection_mood,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_trip_day UNIQUE (trip_id, day_date)
);

CREATE TABLE activities (
    id SERIAL PRIMARY KEY,
    itinerary_day_id INTEGER NOT NULL REFERENCES itinerary_days(id) ON DELETE CASCADE,
    title VARCHAR(255) NOT NULL,
    activity_type VARCHAR(80) NOT NULL,
    neighborhood VARCHAR(120),
    address VARCHAR(255),
    start_time VARCHAR(10),
    end_time VARCHAR(10),
    latitude NUMERIC(10,6),
    longitude NUMERIC(10,6),
    estimated_cost_eur NUMERIC(12,2),
    notes TEXT,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE TABLE currency_rates (
    id SERIAL PRIMARY KEY,
    rate_date DATE NOT NULL,
    base_currency currency_code NOT NULL,
    target_currency currency_code NOT NULL,
    rate NUMERIC(12,6) NOT NULL,
    source VARCHAR(120) NOT NULL DEFAULT 'manual',
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_rate UNIQUE (rate_date, base_currency, target_currency)
);
