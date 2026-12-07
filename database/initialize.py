import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / 'data/database/kashmir.db'

SCHEMA = '''
CREATE TABLE IF NOT EXISTS sources (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    repository TEXT NOT NULL,
    revision TEXT NOT NULL,
    licence_status TEXT NOT NULL,
    verification_status TEXT NOT NULL DEFAULT 'UNVERIFIED',
    UNIQUE(repository, revision)
);
CREATE TABLE IF NOT EXISTS source_files (
    id INTEGER PRIMARY KEY,
    source_id INTEGER NOT NULL REFERENCES sources(id),
    relative_path TEXT NOT NULL,
    collection TEXT NOT NULL,
    language TEXT NOT NULL,
    variant TEXT NOT NULL,
    sha256 TEXT NOT NULL,
    record_count INTEGER NOT NULL CHECK(record_count >= 0),
    UNIQUE(source_id, relative_path, sha256)
);
CREATE TABLE IF NOT EXISTS source_records (
    id INTEGER PRIMARY KEY,
    file_id INTEGER NOT NULL REFERENCES source_files(id),
    source_index INTEGER NOT NULL CHECK(source_index >= 0),
    original_json TEXT NOT NULL,
    record_sha256 TEXT NOT NULL,
    original_text TEXT,
    hadith_number TEXT,
    arabic_number TEXT,
    original_reference TEXT,
    text_status TEXT NOT NULL,
    UNIQUE(file_id, source_index)
);
CREATE TABLE IF NOT EXISTS scholarly_grades (
    id INTEGER PRIMARY KEY,
    record_id INTEGER NOT NULL REFERENCES source_records(id),
    grade_index INTEGER NOT NULL,
    scholar TEXT,
    grade TEXT,
    original_json TEXT NOT NULL,
    verification_status TEXT NOT NULL DEFAULT 'UNVERIFIED',
    UNIQUE(record_id, grade_index)
);
CREATE TABLE IF NOT EXISTS verification_reviews (
    id INTEGER PRIMARY KEY,
    record_id INTEGER NOT NULL REFERENCES source_records(id),
    reviewer TEXT NOT NULL,
    authoritative_edition TEXT NOT NULL,
    evidence_reference TEXT NOT NULL,
    review_type TEXT NOT NULL,
    decision TEXT NOT NULL CHECK(decision IN ('APPROVED','REJECTED','UNRESOLVED')),
    review_notes TEXT,
    reviewed_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS release_control (
    id INTEGER PRIMARY KEY CHECK(id = 1),
    status TEXT NOT NULL CHECK(status IN ('BLOCKED','APPROVED')),
    reason TEXT NOT NULL
);
INSERT OR IGNORE INTO release_control VALUES (1,'BLOCKED','Independent verification and redistribution clearance pending');
CREATE INDEX IF NOT EXISTS idx_records_file ON source_records(file_id);
CREATE INDEX IF NOT EXISTS idx_records_hash ON source_records(record_sha256);
CREATE INDEX IF NOT EXISTS idx_grades_record ON scholarly_grades(record_id);
CREATE INDEX IF NOT EXISTS idx_reviews_record ON verification_reviews(record_id);
'''

def main():
    DB.parent.mkdir(parents=True,exist_ok=True)
    with sqlite3.connect(DB) as conn:
        conn.execute('PRAGMA foreign_keys=ON')
        conn.executescript(SCHEMA)
        tables=conn.execute('SELECT name FROM sqlite_master WHERE type=\'table\' ORDER BY name').fetchall()
        print('KASHMIR - DATABASE INITIALIZATION v0.1.0')
        for table in tables:
            print('Created or available:',table[0])
        print('Database integrity:',conn.execute('PRAGMA integrity_check').fetchone()[0])
        print('Release status:',conn.execute('SELECT status FROM release_control WHERE id=1').fetchone()[0])
        print('Database:',DB)

if __name__ == '__main__':
    main()
