-- SQLSpec Migration
-- Version: 0001
-- Description: add receipts
-- Created: 2026-12-08T04:58:36.751849+00:00
-- Author: BeaverNotACat <beavernotacat@gmail.com>

-- name: migrate-0001-up
CREATE TABLE users (
    id UUID PRIMARY KEY,
    nickname TEXT NOT NULL
);

CREATE TYPE integration_provider AS ENUM ('telegram', 'max');

CREATE TABLE external_ids (
    user_id UUID REFERENCES users(id),
    provider integration_provider,
    external_id UUID NOT NULL,

    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    PRIMARY KEY (user_id, provider),
    UNIQUE(provider, external_id)
);

CREATE TABLE receipts (
    id UUID PRIMARY KEY,
    title TEXT NOT NULL,

    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE participants (
    user_id UUID REFERENCES users(id),
    receipt_id UUID REFERENCES receipts(id),
    is_owner BOOLEAN NOT NULL,

    PRIMARY KEY (user_id, receipt_id)
);

CREATE TABLE line_items (
    id UUID PRIMARY KEY,
    receipt_id UUID NOT NULL REFERENCES receipts(id),
    name TEXT NOT NULL,
    unit_price DECIMAL(10, 2) NOT NULL CHECK (unit_price > 0),
    total_amount DECIMAL(10, 4) NOT NULL CHECK (total_amount > 0) 
);

CREATE TYPE assignment_kind AS ENUM ('consumer', 'payer');

CREATE TABLE assignments (
    line_item_id UUID REFERENCES line_items(id),
    user_id UUID REFERENCES users(id),
    kind assignment_kind,
    amount DECIMAL(10, 4) NOT NULL CHECK (amount > 0),

    PRIMARY KEY (line_item_id, user_id, kind)
);


-- name: migrate-0001-down
DROP TABLE assignments;
DROP TABLE line_items;
DROP TABLE participants;
DROP TABLE receipts;
DROP TABLE external_ids;
DROP TABLE users;
DROP TYPE integration_provider;
DROP TYPE assignment_kind;
