-- D1 schema for Bask Marketplace order book
-- Apply with: wrangler d1 execute bask-marketplace --file=src/schema.sql

CREATE TABLE IF NOT EXISTS orders (
  order_id            TEXT PRIMARY KEY,
  seller              TEXT NOT NULL,
  buyer               TEXT,
  from_token_id       TEXT NOT NULL,
  to_token_id         TEXT NOT NULL DEFAULT '0',
  from_amount         TEXT NOT NULL,       -- kWh as string (avoid float precision)
  to_amount           TEXT NOT NULL DEFAULT '0',
  price_usdc_per_kwh  REAL NOT NULL,
  status              TEXT NOT NULL DEFAULT 'open'
                      CHECK (status IN ('open','matched','filled','cancelled','expired')),
  deadline            INTEGER NOT NULL,
  seller_sig          TEXT,
  buyer_sig           TEXT,
  settlement_tx_hash  TEXT,
  created_at          INTEGER NOT NULL,
  updated_at          INTEGER NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_orders_status ON orders(status);
CREATE INDEX IF NOT EXISTS idx_orders_from_token ON orders(from_token_id, status);
CREATE INDEX IF NOT EXISTS idx_orders_to_token ON orders(to_token_id, status);
CREATE INDEX IF NOT EXISTS idx_orders_seller ON orders(seller);
CREATE INDEX IF NOT EXISTS idx_orders_deadline ON orders(deadline, status);

CREATE TABLE IF NOT EXISTS twap (
  token_id            TEXT NOT NULL,
  timestamp           INTEGER NOT NULL,
  price_usdc_per_kwh  REAL NOT NULL,
  PRIMARY KEY (token_id, timestamp)
);

CREATE INDEX IF NOT EXISTS idx_twap_token ON twap(token_id, timestamp DESC);
