skills:
  - name: classify_complaint
    description: Classify a single complaint row into category, priority, reason, and flag.
    input: dict containing row data, specifically 'complaint_id' and 'description'.
    output: dict containing keys 'complaint_id', 'category', 'priority', 'reason', 'flag'.
    error_handling: Return category 'Other', flag 'NEEDS_REVIEW', and state the error in reason.

  - name: batch_classify
    description: Read input CSV, apply classify_complaint per row, write to output CSV.
    input: input_path (str) and output_path (str) to CSV files.
    output: None (writes directly to file).
    error_handling: Catch row-level errors, flag as NEEDS_REVIEW, and continue processing so as not to crash on bad rows.
