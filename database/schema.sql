CREATE TABLE test_reports (
    id SERIAL PRIMARY KEY,
    filename TEXT,
    test_type TEXT,
    fault_type TEXT,
    status TEXT,
    recommendation TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
