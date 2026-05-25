import re
from typing import Tuple

def validate_text_input(text: str) -> Tuple[bool, str]:
    """
    Validate text input for sentiment analysis
    
    Returns:
        (is_valid, error_message)
    """
    if not text:
        return False, "Text cannot be empty"
    
    if not isinstance(text, str):
        return False, "Input must be a string"
    
    text = text.strip()
    
    if len(text) < 1:
        return False, "Text must contain at least 1 character"
    
    if len(text) > 5000:
        return False, "Text exceeds maximum length of 5000 characters"
    
    # Check if text contains meaningful characters
    if not re.search(r'[a-zA-Z0-9]', text):
        return False, "Text must contain at least one alphanumeric character"
    
    return True, ""

def sanitize_text(text: str) -> str:
    """Sanitize text input"""
    # Remove excessive whitespace
    text = ' '.join(text.split())
    
    # Remove control characters
    text = ''.join(char for char in text if ord(char) >= 32 or char == '\n')
    
    # Limit length
    if len(text) > 5000:
        text = text[:5000]
    
    return text