CREATE TABLE IF NOT EXISTS books (
    id    SERIAL PRIMARY KEY,
    title TEXT NOT NULL
);

INSERT INTO books (title)
SELECT t FROM (VALUES ('Dune'), ('Neuromancer'), ('Solaris'), ('Hyperion')) AS s(t)
WHERE NOT EXISTS (SELECT 1 FROM books);
