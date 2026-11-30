
CREATE TABLE IF NOT EXISTS posts (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL,
    title VARCHAR(500) NOT NULL,
    body TEXT NOT NULL,
    title_length INTEGER NOT NULL CHECK (title_length >= 1),
    ingested_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS ix_posts_user_id
    ON posts (user_id);

CREATE INDEX IF NOT EXISTS ix_posts_user_id_id
    ON posts (user_id, id);
