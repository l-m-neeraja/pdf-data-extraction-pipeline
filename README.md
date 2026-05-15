# Automated PDF Data Extraction Pipeline for Financial Filings

This pipeline automates the extraction of structured data (metadata, financial tables, and footnotes) from SEC 10-K PDF filings.

## Setup & Running

This project uses Docker and Docker Compose to ensure a reproducible environment.

1.  **Place input PDFs**: Copy any SEC 10-K PDFs you want to process into the `input_data/` directory.
2.  **Build the container**:
    ```bash
    docker-compose build
    ```
3.  **Run the pipeline**:
    To output to SQLite:
    ```bash
    docker-compose run pdf-pipeline --input-dir input_data --output-format sqlite --confidence-threshold 0.5
    ```
    To output to Parquet:
    ```bash
    docker-compose run pdf-pipeline --input-dir input_data --output-format parquet --confidence-threshold 0.5
    ```
4.  **View results**: Check the `output_data/` directory for the extracted database/parquet files and the `run_summary.json` report.

## ### Pipeline Limitations

While this pipeline is designed to be robust and handle multi-page tables and footnotes, it relies on heuristic-based parsing which inherently has failure modes. The pipeline uses `pdfplumber`, which depends on text layers. Therefore, tables that are embedded as images (scanned documents without proper OCR) will be completely missed. Documents with extremely unconventional formatting, such as dense multi-column text that visually resembles a table but structurally lacks alignment, will yield garbage data. Heavily scanned documents with poor OCR quality often introduce non-ASCII characters, which will severely degrade the structural confidence score and likely cause tables to be dropped entirely. Additionally, highly customized header row spans that do not align perfectly with column widths might be incorrectly stitched or fragmented.
