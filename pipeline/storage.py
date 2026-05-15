import sqlite3
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
import os

def save_to_sqlite(metadata, financial_tables, footnotes, output_dir):
    db_path = os.path.join(output_dir, 'output.db')
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Create tables
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS metadata (
            source_file TEXT NOT NULL,
            company_name TEXT,
            cik TEXT,
            fiscal_year_end TEXT,
            extraction_timestamp TEXT NOT NULL
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS financial_tables (
            table_id INTEGER PRIMARY KEY AUTOINCREMENT,
            source_file TEXT NOT NULL,
            page_number INTEGER NOT NULL,
            table_json TEXT NOT NULL,
            confidence_score REAL NOT NULL
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS footnotes (
            footnote_id INTEGER PRIMARY KEY AUTOINCREMENT,
            source_file TEXT NOT NULL,
            page_number INTEGER NOT NULL,
            footnote_text TEXT NOT NULL
        )
    ''')

    # Insert metadata
    for m in metadata:
        cursor.execute('''
            INSERT INTO metadata (source_file, company_name, cik, fiscal_year_end, extraction_timestamp)
            VALUES (?, ?, ?, ?, ?)
        ''', (m.get('source_file'), m.get('company_name'), m.get('cik'), m.get('fiscal_year_end'), m.get('extraction_timestamp')))

    # Insert financial tables
    for ft in financial_tables:
        cursor.execute('''
            INSERT INTO financial_tables (source_file, page_number, table_json, confidence_score)
            VALUES (?, ?, ?, ?)
        ''', (ft.get('source_file'), ft.get('page_number'), ft.get('table_json'), ft.get('confidence_score')))

    # Insert footnotes
    for fn in footnotes:
        cursor.execute('''
            INSERT INTO footnotes (source_file, page_number, footnote_text)
            VALUES (?, ?, ?)
        ''', (fn.get('source_file'), fn.get('page_number'), fn.get('footnote_text')))

    conn.commit()
    conn.close()

def save_to_parquet(metadata, financial_tables, footnotes, output_dir):
    if metadata:
        df_meta = pd.DataFrame(metadata)
        # Ensure schema order and types
        df_meta = df_meta[['source_file', 'company_name', 'cik', 'fiscal_year_end', 'extraction_timestamp']]
        df_meta['source_file'] = df_meta['source_file'].astype(str)
        # Handle None explicitly if possible, pandas does ok usually
        df_meta.to_parquet(os.path.join(output_dir, 'metadata.parquet'), index=False)

    if financial_tables:
        df_ft = pd.DataFrame(financial_tables)
        df_ft = df_ft[['source_file', 'page_number', 'table_json', 'confidence_score']]
        df_ft['source_file'] = df_ft['source_file'].astype(str)
        df_ft['page_number'] = df_ft['page_number'].astype('int64')
        df_ft['table_json'] = df_ft['table_json'].astype(str)
        df_ft['confidence_score'] = df_ft['confidence_score'].astype(float)
        df_ft.to_parquet(os.path.join(output_dir, 'financial_tables.parquet'), index=False)

    if footnotes:
        df_fn = pd.DataFrame(footnotes)
        df_fn = df_fn[['source_file', 'page_number', 'footnote_text']]
        df_fn['source_file'] = df_fn['source_file'].astype(str)
        df_fn['page_number'] = df_fn['page_number'].astype('int64')
        df_fn['footnote_text'] = df_fn['footnote_text'].astype(str)
        df_fn.to_parquet(os.path.join(output_dir, 'footnotes.parquet'), index=False)
