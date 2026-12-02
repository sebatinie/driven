class UserNotFoundError(Exception):
    """Raised by User.process_data() when a record it depends on cannot be found."""
