-- Smart E-Mobility Hub MVP schema. Initialize using npm run db:init to seed.
CREATE TABLE IF NOT EXISTS mobility_meta (id integer PRIMARY KEY CHECK(id=1), version integer NOT NULL);
CREATE TABLE IF NOT EXISTS mobility_hubs (id text PRIMARY KEY, data jsonb NOT NULL CHECK(data->>'id'=id));
CREATE TABLE IF NOT EXISTS mobility_vehicles (id text PRIMARY KEY, data jsonb NOT NULL CHECK(data->>'id'=id));
CREATE TABLE IF NOT EXISTS mobility_reservations (id text PRIMARY KEY, data jsonb NOT NULL CHECK(data->>'id'=id));
CREATE TABLE IF NOT EXISTS mobility_trips (id text PRIMARY KEY, data jsonb NOT NULL CHECK(data->>'id'=id));
CREATE TABLE IF NOT EXISTS mobility_parking (id text PRIMARY KEY, data jsonb NOT NULL CHECK(data->>'id'=id));
CREATE TABLE IF NOT EXISTS mobility_chargers (id text PRIMARY KEY, data jsonb NOT NULL CHECK(data->>'id'=id));
CREATE TABLE IF NOT EXISTS mobility_charging (id text PRIMARY KEY, data jsonb NOT NULL CHECK(data->>'id'=id));
CREATE TABLE IF NOT EXISTS mobility_sessions (id text PRIMARY KEY, data jsonb NOT NULL CHECK(data->>'id'=id));
CREATE TABLE IF NOT EXISTS mobility_orders (id text PRIMARY KEY, data jsonb NOT NULL CHECK(data->>'id'=id));
CREATE TABLE IF NOT EXISTS mobility_items (id text PRIMARY KEY, data jsonb NOT NULL CHECK(data->>'id'=id));
CREATE TABLE IF NOT EXISTS mobility_holds (id text PRIMARY KEY, data jsonb NOT NULL CHECK(data->>'id'=id));
CREATE TABLE IF NOT EXISTS mobility_incidents (id text PRIMARY KEY, data jsonb NOT NULL CHECK(data->>'id'=id));
CREATE TABLE IF NOT EXISTS mobility_simulations (id text PRIMARY KEY, data jsonb NOT NULL CHECK(data->>'id'=id));
CREATE TABLE IF NOT EXISTS mobility_events (id text PRIMARY KEY, data jsonb NOT NULL CHECK(data->>'id'=id));
CREATE UNIQUE INDEX IF NOT EXISTS mobility_active_reservation ON mobility_reservations ((data->>'vehicle')) WHERE data->>'status'='CONFIRMED';
CREATE UNIQUE INDEX IF NOT EXISTS mobility_charger_slot ON mobility_charging ((data->>'charger'),(data->>'date'),(data->>'slot')) WHERE data->>'status' IN ('CONFIRMED','CHARGING');

-- Extension tables (safe to initialize on existing installations).
CREATE TABLE IF NOT EXISTS mobility_tickets (id text PRIMARY KEY, data jsonb NOT NULL CHECK(data->>'id'=id));
CREATE TABLE IF NOT EXISTS mobility_announcements (id text PRIMARY KEY, data jsonb NOT NULL CHECK(data->>'id'=id));
CREATE TABLE IF NOT EXISTS mobility_profiles (id text PRIMARY KEY, data jsonb NOT NULL CHECK(data->>'id'=id));

-- v1.3 supplemental tables
CREATE TABLE IF NOT EXISTS mobility_bookmarks (id text PRIMARY KEY, data jsonb NOT NULL CHECK(data->>'id'=id));
CREATE TABLE IF NOT EXISTS mobility_noticeReads (id text PRIMARY KEY, data jsonb NOT NULL CHECK(data->>'id'=id));
CREATE TABLE IF NOT EXISTS mobility_ratings (id text PRIMARY KEY, data jsonb NOT NULL CHECK(data->>'id'=id));
CREATE TABLE IF NOT EXISTS mobility_workOrders (id text PRIMARY KEY, data jsonb NOT NULL CHECK(data->>'id'=id));
