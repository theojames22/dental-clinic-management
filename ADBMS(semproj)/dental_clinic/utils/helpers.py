# utils/helpers.py
import re
from datetime import datetime

def validate_email(email):
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_phone(phone):
    pattern = r'^\+?[\d\s-]{10,}$'
    return re.match(pattern, phone) is not None

def format_date(date_string):
    try:
        date_obj = datetime.strptime(date_string, '%Y-%m-%d')
        return date_obj.strftime('%B %d, %Y')
    except:
        return date_string

def format_datetime(datetime_string):
    try:
        dt_obj = datetime.strptime(datetime_string, '%Y-%m-%d %H:%M:%S')
        return dt_obj.strftime('%B %d, %Y at %I:%M %p')
    except:
        return datetime_string