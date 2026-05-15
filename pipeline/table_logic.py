def stitch_tables(raw_tables):
    """
    Stitches consecutive tables if they appear to be part of the same logical table spanning multiple pages.
    """
    if not raw_tables:
        return []
    
    stitched = []
    current_table = None

    for r_table in raw_tables:
        if current_table is None:
            current_table = {
                'page_number': r_table['page_number'],
                'data': r_table['data']
            }
        else:
            prev_data = current_table['data']
            curr_data = r_table['data']
            
            # Stitching heuristic: If the number of columns matches, assume continuation.
            # In real SEC filings, you might also check if headers repeat or if page numbers are consecutive.
            if len(prev_data) > 0 and len(curr_data) > 0 and len(prev_data[0]) == len(curr_data[0]):
                current_table['data'].extend(curr_data)
            else:
                stitched.append(current_table)
                current_table = {
                    'page_number': r_table['page_number'],
                    'data': r_table['data']
                }
    
    if current_table:
        stitched.append(current_table)

    return stitched

def calculate_confidence(table_data):
    """
    Calculates a confidence score between 0.0 and 1.0 based on structural and content heuristics.
    """
    if not table_data or len(table_data) == 0:
        return 0.0
    
    # 1. Structural integrity (consistent columns)
    try:
        num_cols = max(len(row) for row in table_data)
    except:
        return 0.0
        
    if num_cols == 0: return 0.0
    
    consistent_rows = sum(1 for row in table_data if len(row) == num_cols)
    structural_score = consistent_rows / len(table_data)
    
    # 2. Numeric density
    num_cells_with_numbers = 0
    total_cells = 0
    for row in table_data:
        for cell in row:
            if cell is None: continue
            cell_str = str(cell).strip()
            if not cell_str: continue
            
            total_cells += 1
            if any(char.isdigit() for char in cell_str):
                num_cells_with_numbers += 1
                
    numeric_score = num_cells_with_numbers / total_cells if total_cells > 0 else 0.0
    
    # Combine scores
    confidence = (structural_score * 0.6) + (numeric_score * 0.4)
    return round(min(1.0, max(0.0, confidence)), 4)
