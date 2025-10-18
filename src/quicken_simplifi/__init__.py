"""
Quicken Simplifi API Wrapper

An unofficial Python API wrapper for Quicken Simplifi using browser automation.
Allows programmatic access to accounts, transactions, and other Simplifi data.
"""

from .api import SimplifiAPI

__version__ = "0.1.0"
__author__ = "Austin DeRosso"
__all__ = ["SimplifiAPI"]
