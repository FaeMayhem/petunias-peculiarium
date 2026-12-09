-- The Lantern & Lancet Society (cups, guest rooms, personal parcels, the sigil).
-- Run once on the D1 database "peculiarium-board" (same database as the notice board, visits and letters).

CREATE TABLE IF NOT EXISTS members (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL DEFAULT '',            -- the name painted on the cup (private unless shown = 'name')
  shown TEXT NOT NULL DEFAULT 'initials',   -- name | initials | private
  public_name TEXT NOT NULL DEFAULT '',
  pattern TEXT NOT NULL DEFAULT 'willow',   -- willow | roses | moths | skull
  room TEXT NOT NULL DEFAULT '{}',          -- {"wall": ..., "quilt": ..., "lamp": ...}
  jars TEXT NOT NULL DEFAULT '{}',          -- specimens found, copied from the member's phone
  rank INTEGER NOT NULL DEFAULT 0,
  tester INTEGER NOT NULL DEFAULT 0,        -- Marie's testers: visits are logged with their name
  backstage INTEGER NOT NULL DEFAULT 0,     -- may use the sigil, and look (not change) backstage
  painted INTEGER NOT NULL DEFAULT 0,
  card_hash TEXT,                           -- SHA-256 of the three-word calling card
  status TEXT NOT NULL DEFAULT 'live',      -- live | held (name waiting for Marie) | gone
  created_at TEXT DEFAULT (datetime('now')),
  updated_at TEXT DEFAULT (datetime('now'))
);
CREATE UNIQUE INDEX IF NOT EXISTS members_card ON members(card_hash);

CREATE TABLE IF NOT EXISTS member_keys (
  key_hash TEXT PRIMARY KEY,                -- SHA-256 of a device key; one per phone the member uses
  member_id INTEGER NOT NULL,
  created_at TEXT DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS parcels (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  addressee TEXT NOT NULL,                  -- what's written on the front ("C.")
  label TEXT NOT NULL DEFAULT '',           -- Marie's own note about it (never shown to visitors)
  word_hash TEXT NOT NULL,                  -- SHA-256 of the word that opens it
  gives TEXT NOT NULL DEFAULT '{}',         -- {"cup":true,"room":true,"tester":true,"backstage":true}
  status TEXT NOT NULL DEFAULT 'waiting',   -- waiting | collected | cancelled
  claimed_by INTEGER,
  claimed_at TEXT,
  created_at TEXT DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS knocks (         -- rate limits for guessing words and calling cards
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  ip_hash TEXT,
  what TEXT,
  created_at TEXT DEFAULT (datetime('now'))
);
CREATE INDEX IF NOT EXISTS knocks_recent ON knocks(ip_hash, what, created_at);

ALTER TABLE visits ADD COLUMN who TEXT NOT NULL DEFAULT '';
