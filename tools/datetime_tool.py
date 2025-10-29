"""
DateTime tool for date and time operations.
Provides date/time manipulation capabilities for the AI Agent.
"""

import os
from datetime import datetime, timedelta
from typing import Dict, Any, Optional
import logging
from tools.base_tool import BaseTool

try:
    import pytz
    PYTZ_AVAILABLE = True
except ImportError:
    PYTZ_AVAILABLE = False
    logging.warning("pytz not available. Timezone operations will be limited.")


class DateTimeTool(BaseTool):
    """
    Tool for date and time operations.
    """
    
    def __init__(self):
        """
        Initialize the datetime tool.
        """
        super().__init__(
            name="datetime",
            description="Get current date/time, convert timezones, and perform date calculations",
            parameters={
                "action": {
                    "type": "string",
                    "description": "Action to perform: 'current', 'timezone_convert', 'date_diff', 'format'",
                    "required": True
                },
                "timezone": {
                    "type": "string",
                    "description": "Timezone for operations (e.g., 'UTC', 'US/Eastern', 'Europe/London')",
                    "required": False
                },
                "date1": {
                    "type": "string",
                    "description": "First date for calculations (ISO format or 'YYYY-MM-DD')",
                    "required": False
                },
                "date2": {
                    "type": "string", 
                    "description": "Second date for calculations (ISO format or 'YYYY-MM-DD')",
                    "required": False
                },
                "format_string": {
                    "type": "string",
                    "description": "Custom format string for date formatting",
                    "required": False
                }
            }
        )
        
        # Common timezone mappings
        self.timezone_mappings = {
            'UTC': 'UTC',
            'EST': 'US/Eastern',
            'PST': 'US/Pacific', 
            'CST': 'US/Central',
            'MST': 'US/Mountain',
            'GMT': 'Europe/London',
            'CET': 'Europe/Paris',
            'JST': 'Asia/Tokyo',
            'IST': 'Asia/Kolkata',
            'AEST': 'Australia/Sydney'
        }
    
    def execute(self, **kwargs) -> Dict[str, Any]:
        """
        Execute datetime operation.
        
        Args:
            action: Action to perform
            timezone: Target timezone
            date1: First date for calculations
            date2: Second date for calculations
            format_string: Custom format string
            
        Returns:
            Dictionary with datetime result
        """
        action = kwargs.get("action", "").lower()
        
        try:
            if action == "current":
                return self._get_current_time(kwargs)
            elif action == "timezone_convert":
                return self._convert_timezone(kwargs)
            elif action == "date_diff":
                return self._calculate_date_diff(kwargs)
            elif action == "format":
                return self._format_date(kwargs)
            else:
                return {
                    "success": False,
                    "result": None,
                    "error": f"Unknown action: {action}. Available actions: current, timezone_convert, date_diff, format"
                }
                
        except Exception as e:
            return {
                "success": False,
                "result": None,
                "error": f"DateTime operation failed: {str(e)}"
            }
    
    def _get_current_time(self, kwargs: Dict[str, Any]) -> Dict[str, Any]:
        """
        Get current date and time.
        
        Args:
            kwargs: Parameters including timezone
            
        Returns:
            Current datetime information
        """
        timezone = kwargs.get("timezone", "UTC")
        tz = self._get_timezone(timezone)
        
        if tz:
            now = datetime.now(tz)
        else:
            now = datetime.now()
        
        return {
            "success": True,
            "result": {
                "datetime": now.isoformat(),
                "timezone": str(tz) if tz else "local",
                "formatted": now.strftime("%Y-%m-%d %H:%M:%S"),
                "timestamp": now.timestamp(),
                "year": now.year,
                "month": now.month,
                "day": now.day,
                "hour": now.hour,
                "minute": now.minute,
                "second": now.second,
                "weekday": now.strftime("%A"),
                "weekday_num": now.weekday()
            },
            "error": None
        }
    
    def _convert_timezone(self, kwargs: Dict[str, Any]) -> Dict[str, Any]:
        """
        Convert datetime between timezones.
        
        Args:
            kwargs: Parameters including source and target timezones
            
        Returns:
            Converted datetime information
        """
        timezone = kwargs.get("timezone", "UTC")
        date_str = kwargs.get("date1", "")
        
        if not date_str:
            # Use current time if no date provided
            source_dt = datetime.now()
        else:
            source_dt = self._parse_date(date_str)
        
        target_tz = self._get_timezone(timezone)
        if not target_tz:
            return {
                "success": False,
                "result": None,
                "error": f"Invalid timezone: {timezone}"
            }
        
        # Convert to target timezone
        if source_dt.tzinfo is None:
            # Assume UTC if no timezone info
            source_dt = source_dt.replace(tzinfo=pytz.UTC) if PYTZ_AVAILABLE else source_dt
        
        converted_dt = source_dt.astimezone(target_tz)
        
        return {
            "success": True,
            "result": {
                "original": source_dt.isoformat(),
                "converted": converted_dt.isoformat(),
                "timezone": str(target_tz),
                "formatted": converted_dt.strftime("%Y-%m-%d %H:%M:%S %Z")
            },
            "error": None
        }
    
    def _calculate_date_diff(self, kwargs: Dict[str, Any]) -> Dict[str, Any]:
        """
        Calculate difference between two dates.
        
        Args:
            kwargs: Parameters including date1 and date2
            
        Returns:
            Date difference information
        """
        date1_str = kwargs.get("date1", "")
        date2_str = kwargs.get("date2", "")
        
        if not date1_str or not date2_str:
            return {
                "success": False,
                "result": None,
                "error": "Both date1 and date2 are required for date difference calculation"
            }
        
        try:
            date1 = self._parse_date(date1_str)
            date2 = self._parse_date(date2_str)
            
            diff = date2 - date1
            
            return {
                "success": True,
                "result": {
                    "date1": date1.isoformat(),
                    "date2": date2.isoformat(),
                    "difference_days": diff.days,
                    "difference_seconds": diff.total_seconds(),
                    "difference_hours": diff.total_seconds() / 3600,
                    "difference_weeks": diff.days / 7,
                    "difference_months": diff.days / 30.44,  # Approximate
                    "difference_years": diff.days / 365.25,  # Approximate
                    "is_positive": diff.days >= 0
                },
                "error": None
            }
            
        except Exception as e:
            return {
                "success": False,
                "result": None,
                "error": f"Date parsing failed: {str(e)}"
            }
    
    def _format_date(self, kwargs: Dict[str, Any]) -> Dict[str, Any]:
        """
        Format date with custom format string.
        
        Args:
            kwargs: Parameters including date and format string
            
        Returns:
            Formatted date information
        """
        date_str = kwargs.get("date1", "")
        format_string = kwargs.get("format_string", "%Y-%m-%d %H:%M:%S")
        
        if not date_str:
            # Use current time if no date provided
            dt = datetime.now()
        else:
            dt = self._parse_date(date_str)
        
        try:
            formatted = dt.strftime(format_string)
            
            return {
                "success": True,
                "result": {
                    "original": dt.isoformat(),
                    "formatted": formatted,
                    "format_string": format_string
                },
                "error": None
            }
            
        except Exception as e:
            return {
                "success": False,
                "result": None,
                "error": f"Date formatting failed: {str(e)}"
            }
    
    def _get_timezone(self, timezone: str) -> Optional[Any]:
        """
        Get timezone object from string.
        
        Args:
            timezone: Timezone string
            
        Returns:
            Timezone object or None
        """
        if not PYTZ_AVAILABLE:
            return None
        
        # Check common mappings first
        if timezone in self.timezone_mappings:
            timezone = self.timezone_mappings[timezone]
        
        try:
            return pytz.timezone(timezone)
        except:
            return None
    
    def _parse_date(self, date_str: str) -> datetime:
        """
        Parse date string into datetime object.
        
        Args:
            date_str: Date string to parse
            
        Returns:
            Parsed datetime object
        """
        # Try common formats
        formats = [
            "%Y-%m-%d %H:%M:%S",
            "%Y-%m-%d",
            "%Y-%m-%dT%H:%M:%S",
            "%Y-%m-%dT%H:%M:%SZ",
            "%Y-%m-%dT%H:%M:%S.%f",
            "%Y-%m-%dT%H:%M:%S.%fZ"
        ]
        
        for fmt in formats:
            try:
                return datetime.strptime(date_str, fmt)
            except ValueError:
                continue
        
        # Try ISO format parsing
        try:
            return datetime.fromisoformat(date_str.replace('Z', '+00:00'))
        except ValueError:
            pass
        
        raise ValueError(f"Unable to parse date: {date_str}")
    
    def validate_input(self, **kwargs) -> bool:
        """
        Validate datetime input parameters.
        
        Args:
            **kwargs: Parameters to validate
            
        Returns:
            True if valid, False otherwise
        """
        if not super().validate_input(**kwargs):
            return False
        
        action = kwargs.get("action", "").lower()
        if action not in ["current", "timezone_convert", "date_diff", "format"]:
            self.logger.warning(f"Invalid action: {action}")
            return False
        
        # Validate timezone if provided
        timezone = kwargs.get("timezone")
        if timezone and PYTZ_AVAILABLE:
            if timezone not in self.timezone_mappings:
                try:
                    pytz.timezone(timezone)
                except:
                    self.logger.warning(f"Invalid timezone: {timezone}")
                    return False
        
        return True
