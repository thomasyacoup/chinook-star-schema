import os
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine


def setup_target_db(target_engine):
    TARGET_SETUP_SQL = Path(Path.cwd() / "src/sql/target_db_setup.sql")
    
    query = TARGET_SETUP_SQL.read_text(encoding="utf-8")
    with target_engine.begin() as db:
        db.exec_driver_sql(query)

def load_dim_track(source, target):
    query = """SELECT 
t.track_id AS track_id,
t.name AS name,
g.name AS genre,
al.title AS album,
a.name AS artist,
mt.name AS media_type,
t.composer,
t.milliseconds,
t.bytes,
t.unit_price AS unitprice
FROM track t
JOIN album al ON al.album_id = t.album_id 
JOIN artist a ON a.artist_id = al.artist_id 
JOIN genre g ON g.genre_id = t.genre_id 
JOIN media_type mt ON mt.media_type_id = t.media_type_id"""
    df = pd.read_sql(query, source)
    df.to_sql(
        name="dim_track",
        con=target,
        index=False,
        if_exists="append"
    )

    return df

def load_dim_customer(source, target):
    df = pd.read_sql("SELECT * FROM customer", source)
    df.to_sql(
        name="dim_customer",
        con=target,
        index=False,
        if_exists="append"
    )
    return df 

def load_dim_bill_info(source, target):
    query = """SELECT 
i.invoice_id AS bill_id,
i.billing_address AS address,
i.billing_city AS city ,
i.billing_state AS state,
i.billing_country AS country,
i.billing_postal_code AS postal_code
FROM invoice i"""
    df = pd.read_sql(query, source)
    df.to_sql(
        name="dim_bill_info",
        con=target,
        index=False,
        if_exists="append",
    )
    return df

def load_dim_date(source, target):
    query = """SELECT DISTINCT
i.invoice_date::DATE AS full_date,
EXTRACT(DAY FROM i.invoice_date) AS day,
to_char(i.invoice_date, 'FMday') AS day_name,
EXTRACT(DOW FROM i.invoice_date) AS day_of_week,
EXTRACT(WEEK FROM i.invoice_date) AS week_number,
EXTRACT(MONTH FROM i.invoice_date) AS month,
to_char(i.invoice_date, 'FMmonth') AS month_name,
EXTRACT(QUARTER FROM i.invoice_date) AS quarter,
EXTRACT(YEAR FROM i.invoice_date) AS year
FROM invoice i;"""
    df = pd.read_sql(query, source)
    df.to_sql(
        name="dim_date",
        con=target,
        index=False,
        if_exists="append",
    )
    return df

def load_fact_invoice_line(source, target):
    query = """SELECT 
il.invoice_line_id AS invoice_line_id,
c.customer_id AS customer_id,
t.track_id AS track_id,
i.invoice_date::date AS full_date,
i.invoice_id AS bill_id,
il.unit_price AS unit_price,
il.quantity AS quantity,
(il.quantity * il.unit_price) AS total
FROM invoice_line il
JOIN invoice i ON i.invoice_id=il.invoice_id
JOIN customer c ON c.customer_id=i.customer_id
JOIN track t ON t.track_id=il.track_id
"""
    df = pd.read_sql(query, source)
    df.to_sql(
        name="fact_invoice_line",
        con=target,
        index=False,
        if_exists="append",
    )

    return df
def main():
    load_dotenv()

    SOURCE_DATABASE_URL = os.getenv("SOURCE_DATABASE_URL")
    TARGET_DATABASE_URL = os.getenv("TARGET_DATABASE_URL")

    if not SOURCE_DATABASE_URL:
        raise Exception("Missing source database connection url from the (.env) file.")  # noqa: TRY002
    if not TARGET_DATABASE_URL:
        raise Exception("Missing target database connection url from the (.env) file.")  # noqa: TRY002

    source = create_engine(SOURCE_DATABASE_URL)
    target = create_engine(TARGET_DATABASE_URL)

    setup_target_db(target)

    load_dim_track(source, target)
    load_dim_customer(source, target)
    load_dim_bill_info(source, target)
    load_dim_date(source, target)
    load_fact_invoice_line(source, target)
    
    
if __name__ == "__main__":
    main()
