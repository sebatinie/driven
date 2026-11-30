import time
from collections import defaultdict

def process_and_log_errors(error_events: List[Dict[str,Any]])->int:
    if not error_events:
        return 0
    
    logged_count = 0
    seen_errors = defaultdict(list)
    
    for event in sorted(error_events, key=lambda e: e.get("timestamp", float("inf"))):
        try:
            current_time = event['timestamp']
            message = event['message']
            level = event['level']
            
            if not isinstance(current_time,(int,float)):
                raise ValueError("Invalid timestamp")
            # Check for duplicate errors within 5 second window
            if message in seen_errors:
                if current_time - seen_errors[message] <= 5:
                    continue
            
            # Log the error
            log_entry = f"[{level}] {message} at {current_time}"
            print(log_entry)
            seen_errors[message] = current_time
            logged_count += 1
        
        except KeyError:
            print("Error: Missing required field")
        except ValueError as e:
            print(f"Error:{e}")
        except Exception as e:
            print(f"Unexpected error:{e}")
    
    return logged_count

# Test with sample data
errors = [
    {'timestamp': 100, 'message': 'Database connection failed', 'level': 'ERROR'},
    {'timestamp': 102, 'message': 'Database connection failed', 'level': 'ERROR'},
    {'timestamp': 106, 'message': 'Database connection failed', 'level': 'ERROR'},
    {'timestamp': 110, 'message': 'Timeout occurred', 'level': 'WARNING'},
    {'timestamp': 111, 'message': 'Timeout occurred', 'level': 'WARNING'},
    {'timestamp': 120, 'message': 'Database connection failed', 'level': 'ERROR'},
]

print(f"Logged errors: {process_and_log_errors(errors)}")