PRAGMA foreign_keys = ON;
CREATE TABLE users (
    user_id TEXT PRIMARY KEY NOT NULL CHECK (length(user_id) > 0),
    signup_date TEXT NOT NULL,
    channel TEXT NOT NULL CHECK (length(channel) > 0),
    product TEXT NOT NULL CHECK (length(product) > 0)
);
CREATE TABLE kyc (
    user_id TEXT PRIMARY KEY NOT NULL REFERENCES users(user_id),
    approved_date TEXT NOT NULL
);
CREATE TABLE transactions (
    transaction_id TEXT PRIMARY KEY NOT NULL CHECK (length(transaction_id) > 0),
    user_id TEXT NOT NULL REFERENCES users(user_id),
    transaction_date TEXT NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('success','failed')),
    amount_paise INTEGER NOT NULL CHECK (amount_paise > 0)
);
CREATE INDEX idx_transactions_user_date ON transactions(user_id, transaction_date);
CREATE TABLE config (
    start_date TEXT NOT NULL,
    cutoff_date TEXT NOT NULL
);
