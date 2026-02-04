"""
Common utilities package initialization
"""

# Make logging utilities easily importable
from .logging import get_client_ip

__all__ = [
    'get_client_ip',
]
