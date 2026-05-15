import argparse
import os
import sys
import traceback
from pipeline.orchestrator import run_pipeline

def main():
    parser = argparse.ArgumentParser(description="PDF Data Extraction Pipeline for Financial Filings.")
    parser.add_argument("--input-dir", required=True, help="Directory containing input PDF files.")
    parser.add_argument("--output-format", choices=['sqlite', 'parquet'], required=True, help="Desired output format.")
    parser.add_argument("--confidence-threshold", type=float, default=0.0, help="Minimum confidence score for tables to be included in the output.")

    args = parser.parse_args()

    print(f"Starting pipeline with the following settings:")
    print(f"Input Directory: {args.input_dir}")
    print(f"Output Format: {args.output_format}")
    print(f"Confidence Threshold: {args.confidence_threshold}")

    if not os.path.isdir(args.input_dir):
        print(f"Error: Input directory {args.input_dir} does not exist.")
        sys.exit(1)

    # Use output_data relative to current dir or absolute path. In docker it's mapped to /app/output_data.
    # To support local running we'll just create output_data in the cwd if not provided as argument.
    output_dir = "output_data"
    os.makedirs(output_dir, exist_ok=True)

    try:
        run_pipeline(args.input_dir, output_dir, args.output_format, args.confidence_threshold)
    except Exception as e:
        print(f"Critical pipeline error: {e}")
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
