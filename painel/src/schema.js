// Criado a partir de schema.sql (o Worker cria as tabelas sozinho na primeira vez).
export const SCHEMA = `CREATE TABLE IF NOT EXISTS orders (
  id TEXT PRIMARY KEY, ts INTEGER, upd INTEGER, status TEXT, method TEXT,
  gross REAL, net REAL, fee REAL, product TEXT, is_bump INTEGER DEFAULT 0, offer TEXT,
  email TEXT, phone TEXT, name TEXT, purge_at INTEGER,
  utm_source TEXT, utm_medium TEXT, utm_campaign TEXT, utm_content TEXT, utm_term TEXT,
  ad_id TEXT, fbclid TEXT, fbc TEXT, fbp TEXT, vid TEXT, origin TEXT
);
CREATE INDEX IF NOT EXISTS ix_orders_ts ON orders(ts);
CREATE INDEX IF NOT EXISTS ix_orders_email ON orders(email);
CREATE TABLE IF NOT EXISTS visits (
  vid TEXT PRIMARY KEY, first_ts INTEGER, last_ts INTEGER, country TEXT, region TEXT, asn INTEGER,
  ua TEXT, fbclid TEXT, fbc TEXT, fbp TEXT, utm_source TEXT, utm_medium TEXT, utm_campaign TEXT,
  utm_content TEXT, utm_term TEXT, ad_id TEXT, page TEXT, hits INTEGER DEFAULT 1, bot INTEGER DEFAULT 0, bot_why TEXT
);
CREATE INDEX IF NOT EXISTS ix_visits_fbclid ON visits(fbclid);
CREATE INDEX IF NOT EXISTS ix_visits_fbp ON visits(fbp);
CREATE INDEX IF NOT EXISTS ix_visits_first ON visits(first_ts);
CREATE TABLE IF NOT EXISTS events (
  id INTEGER PRIMARY KEY AUTOINCREMENT, ts INTEGER, vid TEXT, name TEXT, event_id TEXT, page TEXT,
  bot INTEGER DEFAULT 0, capi_ok INTEGER, capi_err TEXT
);
CREATE INDEX IF NOT EXISTS ix_events_ts ON events(ts);
CREATE TABLE IF NOT EXISTS meta_daily (
  day TEXT, ad_id TEXT, spend REAL DEFAULT 0, impressions INTEGER DEFAULT 0, link_clicks INTEGER DEFAULT 0,
  lpv INTEGER DEFAULT 0, ic INTEGER DEFAULT 0, purchases INTEGER DEFAULT 0, PRIMARY KEY (day, ad_id)
);
CREATE TABLE IF NOT EXISTS meta_entities (
  id TEXT PRIMARY KEY, level TEXT, name TEXT, status TEXT, campaign_id TEXT, adset_id TEXT, thumb TEXT, budget REAL
);
CREATE TABLE IF NOT EXISTS fx (ts INTEGER, rate REAL, source TEXT);
CREATE TABLE IF NOT EXISTS offers (
  id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, kw_product TEXT, kw_campaign TEXT, kw_main TEXT
);
CREATE TABLE IF NOT EXISTS settings (k TEXT PRIMARY KEY, v TEXT);
`;
