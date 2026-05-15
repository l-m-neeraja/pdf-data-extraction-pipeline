import os
import json
from datetime import datetime, timezone
from pipeline.extractor import extract_pdf_data
from pipeline.table_logic import stitch_tables, calculate_confidence
from pipeline.storage import save_to_sqlite, save_to_parquet

def run_pipeline(input_dir, output_dir, output_format, confidence_threshold):
    total_files_processed = 0
    files_with_errors = []
    total_tables_extracted = 0
    tables_below_threshold = 0
    total_confidence = 0.0

    all_metadata = []
    all_financial_tables = []
    all_footnotes = []

    for filename in os.listdir(input_dir):
        if not filename.lower().endswith('.pdf'):
            continue
        
        filepath = os.path.join(input_dir, filename)
        total_files_processed += 1
        print(f"Processing: {filename}")
        
        try:
            # 1. Extraction
            metadata, raw_tables, footnotes = extract_pdf_data(filepath)
            
            # 2. Add provenance to metadata
            metadata['source_file'] = filename
            metadata['extraction_timestamp'] = datetime.now(timezone.utc).isoformat()
            all_metadata.append(metadata)

            # 3. Table Reconstruction
            stitched_tables = stitch_tables(raw_tables)
            
            # 4. Confidence Scoring and Filtering
            for table in stitched_tables:
                
                score = calculate_confidence(table['data'])
                
                if score < confidence_threshold:
                    tables_below_threshold += 1
                    continue
                
                total_tables_extracted += 1
                total_confidence += score
                all_financial_tables.append({
                    'source_file': filename,
                    'page_number': table['page_number'],
                    'table_json': json.dumps(table['data']),
                    'confidence_score': score
                })
                
            # 5. Add provenance to footnotes
            for footnote in footnotes:
                all_footnotes.append({
                    'source_file': filename,
                    'page_number': footnote['page_number'],
                    'footnote_text': footnote['text']
                })

        except Exception as e:
            print(f"Error processing {filename}: {e}")
            files_with_errors.append(filename)

    # Save data
    if all_metadata or all_financial_tables or all_footnotes:
        if output_format == 'sqlite':
            save_to_sqlite(all_metadata, all_financial_tables, all_footnotes, output_dir)
        elif output_format == 'parquet':
            save_to_parquet(all_metadata, all_financial_tables, all_footnotes, output_dir)

    # Calculate average confidence
    valid_tables_count = total_tables_extracted
    avg_conf = total_confidence / valid_tables_count if valid_tables_count > 0 else 0.0

    # Write summary report
    summary = {
        "total_files_processed": total_files_processed,
        "files_with_errors": files_with_errors,
        "total_tables_extracted": total_tables_extracted + tables_below_threshold,
        "tables_below_threshold": tables_below_threshold,
        "average_confidence_score": avg_conf,
        "run_timestamp": datetime.now(timezone.utc).isoformat()
    }
    
    summary_path = os.path.join(output_dir, 'run_summary.json')
    with open(summary_path, 'w') as f:
        json.dump(summary, f, indent=2)
    print(f"Pipeline completed. Summary written to {summary_path}")
