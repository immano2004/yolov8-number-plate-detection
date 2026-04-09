import re

def validate_plate(text):
    """
    Validate Indian number plate format
    Example: TN01AB1234
    """
    if text is None:
        return False

    text = text.replace(" ", "").upper()

    pattern = r'^[A-Z]{2}[0-9]{2}[A-Z]{1,2}[0-9]{4}$'

    return bool(re.match(pattern, text))