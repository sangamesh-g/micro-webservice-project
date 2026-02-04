"""
Logging Utility Functions

Helper function for logging - simplified version for console-only logging
"""

def get_client_ip(request) -> str:
    """
    Extract client IP from request.
    
    Args:
        request: Django request object
        
    Returns:
        Client IP address as string
    """
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0].strip()
    else:
        ip = request.META.get('REMOTE_ADDR', 'unknown')
    return ip
