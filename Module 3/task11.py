import logging
import time
from collections import defaultdict

def log_and_categorize_errors(error_logs):
    error_counts = defaultdict(int)
    for error in error_logs:
        error_type = error.get('type', 'Unknown')
        error_counts[error_type] += 1
    return error_counts

def retry_with_backoff(operation, max_retries=5):
    try:
            result = operation()
    except Exception as e:
        logging.error(f"Operation failed: {e}")
        retry_count += 1
        if retry_count < max_retries:
            wait_time = 2 * retry_count                
            logging.info(f"Retrying after {wait_time} seconds")
            time.sleep(wait_time)
    return None

def filter_critical_errors(error_logs, error_counts, threshold=2):
    critical_errors = []
    for error in error_logs:
        error_type = error.get('type', 'Unknown')
        if error_counts[error_type] > threshold:
            critical_errors.append(error)
    return critical_errors

def aggregate_error_statistics(error_logs):
    stats = {'total_errors': 0, 'by_type': {}}
    for error in error_logs:
        stats['total_errors'] += 1
        error_type = error.get('type', 'Unknown')
        stats['by_type'][error_type] = (
            stats["by_type"].get(error_type,0)+1
        )
    return stats