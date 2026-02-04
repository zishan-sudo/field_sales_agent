"""Input validation utilities for the field sales agent."""

import re
from typing import Optional


def validate_company_name(company_name: str) -> bool:
    """
    Validate a company name.
    
    Args:
        company_name: The company name to validate
        
    Returns:
        True if valid, False otherwise
    """
    if not company_name or not isinstance(company_name, str):
        return False
    
    # Remove extra whitespace
    company_name = company_name.strip()
    
    # Check minimum length
    if len(company_name) < 2:
        return False
    
    # Check maximum length
    if len(company_name) > 255:
        return False
    
    # Allow letters, numbers, spaces, and common business characters
    pattern = r'^[a-zA-Z0-9\s\-\.\,\&\(\)]+$'
    return bool(re.match(pattern, company_name))


def validate_account_id(account_id: str) -> bool:
    """
    Validate an account ID.
    
    Args:
        account_id: The account ID to validate
        
    Returns:
        True if valid, False otherwise
    """
    if not account_id or not isinstance(account_id, str):
        return False
    
    # Remove whitespace
    account_id = account_id.strip()
    
    # Check minimum length
    if len(account_id) < 1:
        return False
    
    # Check maximum length
    if len(account_id) > 50:
        return False
    
    # Allow alphanumeric characters, hyphens, and underscores
    pattern = r'^[a-zA-Z0-9\-\_]+$'
    return bool(re.match(pattern, account_id))


def validate_email(email: str) -> bool:
    """
    Validate an email address.
    
    Args:
        email: The email address to validate
        
    Returns:
        True if valid, False otherwise
    """
    if not email or not isinstance(email, str):
        return False
    
    # Basic email regex
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email.strip()))


def validate_phone(phone: str) -> bool:
    """
    Validate a phone number.
    
    Args:
        phone: The phone number to validate
        
    Returns:
        True if valid, False otherwise
    """
    if not phone or not isinstance(phone, str):
        return False
    
    # Remove common formatting characters
    cleaned = re.sub(r'[\s\-\(\)]+', '', phone.strip())
    
    # Check if it's all digits and reasonable length
    return cleaned.isdigit() and 10 <= len(cleaned) <= 15


def sanitize_text(text: str, max_length: int = 1000) -> str:
    """
    Sanitize text input by removing potentially harmful content.
    
    Args:
        text: The text to sanitize
        max_length: Maximum allowed length
        
    Returns:
        Sanitized text
    """
    if not text or not isinstance(text, str):
        return ""
    
    # Remove excessive whitespace
    text = re.sub(r'\s+', ' ', text.strip())
    
    # Truncate if too long
    if len(text) > max_length:
        text = text[:max_length].rsplit(' ', 1)[0] + "..."
    
    return text


def extract_company_from_query(query: str) -> Optional[str]:
    """
    Extract company name from a natural language query.
    
    Args:
        query: The user query
        
    Returns:
        Company name if found, None otherwise
    """
    if not query:
        return None
    
    # Common patterns for company references
    patterns = [
        r'(?:prepare me for|prep me for|tell me about|show me)\s+([A-Za-z0-9\s\-\.\&]+?)(?:\s|$)',
        r'(?:for|at|with)\s+([A-Za-z0-9\s\-\.\&]+?)(?:\s|$)',
        r'([A-Za-z][A-Za-z0-9\s\-\.\&]{2,50})(?:\s|$)',
    ]
    
    for pattern in patterns:
        match = re.search(pattern, query, re.IGNORECASE)
        if match:
            company = match.group(1).strip()
            if validate_company_name(company):
                return company
    
    return None
