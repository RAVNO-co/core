-- SQLSpec Migration
-- Version: 20261207154856
-- Description: init
-- Created: 2026-12-07T15:48:56.653953+00:00
-- Author: BeaverNotACat <beavernotacat@gmail.com>

-- name: migrate-20261207154856-up
CREATE TABLE placeholder (
    id INTEGER PRIMARY KEY
);

-- name: migrate-20261207154856-down
DROP TABLE placeholder;
