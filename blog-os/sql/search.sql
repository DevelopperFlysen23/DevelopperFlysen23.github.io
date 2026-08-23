-- blog-os full-text search using SQLite FTS5.
--
-- This schema backs the search box on the static site. The generated HTML
-- pages are indexed once; queries run against the virtual FTS5 table.

-- Create the full-text index over post titles and bodies.
CREATE VIRTUAL TABLE IF NOT EXISTS posts_fts USING fts5(
    title,
    body,
    content='',         -- external content; we store rows directly here
    tokenize='unicode61'
);

-- Helper view that exposes structured post metadata alongside the index.
CREATE TABLE IF NOT EXISTS posts (
    id      INTEGER PRIMARY KEY,
    slug    TEXT NOT NULL,
    title   TEXT NOT NULL,
    date    TEXT NOT NULL,
    path    TEXT NOT NULL
);

-- Index a post. The external content table is optional; here we insert
-- directly into the FTS table so the index is self-contained.
INSERT INTO posts_fts (title, body) VALUES (:title, :body);

-- Example query: search for posts mentioning "scheduler" and "latency".
-- The MATCH operator accepts FTS5 query syntax. Results are ranked by the
-- built-in bm25() function (lower score means more relevant).
SELECT
    p.slug,
    p.title,
    p.date,
    bm25(posts_fts) AS rank
FROM posts_fts f
JOIN posts p ON p.title = f.title
WHERE posts_fts MATCH 'scheduler AND latency'
ORDER BY rank
LIMIT 10;

-- Example: prefix search for anything starting with "boot".
SELECT title, bm25(posts_fts) AS rank
FROM posts_fts
WHERE posts_fts MATCH 'boot*'
ORDER BY rank
LIMIT 10;

-- Example: highlight matched terms in the body for snippet display.
SELECT
    title,
    snippet(posts_fts, 1, '<mark>', '</mark>', '...', 12) AS excerpt
FROM posts_fts
WHERE posts_fts MATCH 'signature'
LIMIT 5;

-- Rebuild the index after a bulk import if needed.
-- INSERT INTO posts_fts(posts_fts) VALUES('rebuild');
