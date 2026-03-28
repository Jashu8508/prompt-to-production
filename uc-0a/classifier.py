"""
UC-0A — Complaint Classifier
Implementation based on RICE → agents.md → skills.md → CRAFT workflow.
"""
import argparse
import csv

SEVERITY_KEYWORDS = ['injury', 'child', 'school', 'hospital', 'ambulance', 'fire', 'hazard', 'fell', 'collapse']

CATEGORY_KEYWORDS = {
    'Pothole': ['pothole'],
    'Flooding': ['flood'],
    'Streetlight': ['streetlight', 'lights out', 'dark'],
    'Waste': ['garbage', 'waste', 'dead animal', 'dumped'],
    'Noise': ['music', 'noise'],
    'Road Damage': ['road surface', 'cracked', 'sinking', 'footpath', 'tiles broken'],
    'Heritage Damage': ['heritage'],
    'Heat Hazard': ['heat'],
    'Drain Blockage': ['drain', 'manhole']
}

def classify_complaint(row: dict) -> dict:
    """
    Classify a single complaint row.
    Returns: dict with keys: complaint_id, category, priority, reason, flag
    """
    desc = row.get('description', '').lower()
    
    if not desc:
        return {
            'complaint_id': row.get('complaint_id', ''),
            'category': 'Other',
            'priority': 'Standard',
            'reason': 'No description provided.',
            'flag': 'NEEDS_REVIEW'
        }
        
    # Priority classification
    priority = 'Standard'
    found_severity_keywords = []
    for kw in SEVERITY_KEYWORDS:
        if kw in desc:
            priority = 'Urgent'
            found_severity_keywords.append(kw)
            
    # Category classification
    matched_categories = []
    found_category_keywords = []
    for cat, kws in CATEGORY_KEYWORDS.items():
        for kw in kws:
            if kw in desc:
                if cat not in matched_categories:
                    matched_categories.append(cat)
                found_category_keywords.append(kw)
    
    flag = ''
    if len(matched_categories) == 1:
        category = matched_categories[0]
    elif len(matched_categories) > 1:
        category = 'Other'
        flag = 'NEEDS_REVIEW'
    else:
        category = 'Other'
        flag = 'NEEDS_REVIEW'
        
    # Reason generation
    reason_words = found_category_keywords + found_severity_keywords
    if reason_words:
        unique_words = sorted(list(set(reason_words)))
        reason = f"Based on keywords: {', '.join(unique_words)}"
    else:
        reason = "Could not identify specific keywords for classification"

    return {
        'complaint_id': row.get('complaint_id', ''),
        'category': category,
        'priority': priority,
        'reason': reason,
        'flag': flag
    }


def batch_classify(input_path: str, output_path: str):
    """
    Read input CSV, classify each row, write results CSV.
    Must: flag nulls, not crash on bad rows, produce output even if some rows fail.
    """
    try:
        with open(input_path, 'r', encoding='utf-8') as fin:
            reader = csv.DictReader(fin)
            fieldnames = reader.fieldnames
            if not fieldnames:
                raise ValueError("Input CSV is empty or has no header.")
                
            out_fieldnames = fieldnames + ['category', 'priority', 'reason', 'flag']
            
            with open(output_path, 'w', encoding='utf-8', newline='') as fout:
                writer = csv.DictWriter(fout, fieldnames=out_fieldnames)
                writer.writeheader()
                
                for row in reader:
                    try:
                        classification = classify_complaint(row)
                        row.update(classification)
                        writer.writerow(row)
                    except Exception as e:
                        # Graceful degradation on bad rows
                        print(f"Warning: Failed to process row {row.get('complaint_id', 'UNKNOWN')}. Error: {e}")
                        row['category'] = 'Other'
                        row['priority'] = 'Standard'
                        row['reason'] = f"Processing Error: {e}"
                        row['flag'] = 'NEEDS_REVIEW'
                        
                        # Add missing keys just in case it's a completely malformed row
                        for field in out_fieldnames:
                            if field not in row:
                                row[field] = ''
                                
                        writer.writerow(row)
    except Exception as e:
        print(f"Fatal error during batch classification: {e}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="UC-0A Complaint Classifier")
    parser.add_argument("--input",  required=True, help="Path to test_[city].csv")
    parser.add_argument("--output", required=True, help="Path to write results CSV")
    args = parser.parse_args()
    batch_classify(args.input, args.output)
    print(f"Done. Results written to {args.output}")
