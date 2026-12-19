DROP TABLE IF EXISTS fact_invoice_line;
DROP TABLE IF EXISTS dim_bill_info;
DROP TABLE IF EXISTS dim_customer;
DROP TABLE IF EXISTS dim_date;
DROP TABLE IF EXISTS dim_track;

CREATE TABLE IF NOT EXISTS dim_track (
    track_id INT PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    album VARCHAR(255),
    artist VARCHAR(255),
    genre VARCHAR(255),
    media_type VARCHAR(255) NOT NULL,
    composer VARCHAR(255),
    milliseconds INTEGER NOT NULL,
    bytes BIGINT,
    unitprice NUMERIC(10, 2) NOT NULL
);

CREATE TABLE IF NOT EXISTS dim_customer (
    customer_id INTEGER PRIMARY KEY,
    first_name VARCHAR(255) NOT NULL,
    last_name VARCHAR(255) NOT NULL,
    address VARCHAR(255),
    city VARCHAR(100),
    state VARCHAR(100),
    country VARCHAR(100),
    postal_code VARCHAR(20),
    phone VARCHAR(30),
    email VARCHAR(255) NOT NULL,
    fax VARCHAR(30),
    company VARCHAR(255),
    support_rep_id INTEGER  
);

CREATE TABLE IF NOT EXISTS dim_bill_info (
    bill_id INTEGER PRIMARY KEY,
    address VARCHAR(255),
    city VARCHAR(100),
    state VARCHAR(100),
    country VARCHAR(100),
    postal_code VARCHAR(20)
);

CREATE TABLE IF NOT EXISTS dim_date (
    full_date DATE PRIMARY KEY,
    day INTEGER,
    day_name VARCHAR(20),
    day_of_week INTEGER,
    week_number INTEGER,
    month INTEGER,
    month_name VARCHAR(20),
    quarter INTEGER,
    year INTEGER
);

CREATE TABLE IF NOT EXISTS fact_invoice_line (
    invoice_line_id INTEGER PRIMARY KEY,
    customer_id INTEGER REFERENCES dim_customer(customer_id),
    track_id INTEGER REFERENCES dim_track(track_id),
    full_date DATE REFERENCES dim_date(full_date),
    bill_id INTEGER REFERENCES dim_bill_info(bill_id),
    unit_price NUMERIC(10,2),
    quantity INTEGER,
    total NUMERIC(12,2)
);

DELETE FROM dim_bill_info;
DELETE FROM dim_customer;
DELETE FROM dim_date;
DELETE FROM dim_track;
DELETE FROM fact_invoice_line;