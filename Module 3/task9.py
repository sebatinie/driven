class BaseApplicationError(Exception):
    def __init__(self,message):
        self.message=message
        super().__init__(message)

class ValidationError(BaseApplicationError):
    pass

class ServiceError(BaseApplicationError):
    pass

class DataError(BaseApplicationError):
    pass

error_mapping = {
    'validation': ValidationError,
    'service': ServiceError,
    'data': DataError
}

def filter_critical_errors(error_list):
    critical_errors = []
    for error_type, message, severity in error_list:
        if error_type in error_mapping and severity > 8:
            error =error_mapping[error_type](message)
            if isinstance(error,BaseApplicationError):
                critival_errors.append(
                    (
                        type(error).__name__,
                        error.message,
                        severity
                    )
                )
    return critical_errors

errors = [
    ('validation', 'Invalid input format', 9),
    ('service', 'Connection timeout', 8),
    ('data', 'Missing required field', 10),
    ('unknown', 'Unknown error', 9),
    ('validation', 'Invalid email', 7),
]

result = filter_critical_errors(errors)
for error in result:
    print(error)