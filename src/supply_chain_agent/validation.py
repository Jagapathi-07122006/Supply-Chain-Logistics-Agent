from datetime import date
from math import isfinite
from .errors import InputValidationError

def require_mapping(value, field="input"):
    if not isinstance(value, dict):
        raise InputValidationError(f"{field} must be an object")
    return value

def require_list(value, field):
    if not isinstance(value, list):
        raise InputValidationError(f"{field} must be a list")
    return value

def required_text(data, key):
    value=data.get(key)
    if not isinstance(value, str) or not value.strip():
        raise InputValidationError(f"{key} must be a non-empty string")
    return value.strip()

def number(data, key, *, minimum=None, allow_zero=True):
    value=data.get(key)
    if isinstance(value, bool) or not isinstance(value, (int,float)) or not isfinite(value):
        raise InputValidationError(f"{key} must be a finite number")
    if minimum is not None and value < minimum:
        raise InputValidationError(f"{key} must be >= {minimum}")
    if not allow_zero and value == 0:
        raise InputValidationError(f"{key} must be greater than zero")
    return float(value)

def optional_date(data, key):
    value=data.get(key)
    if value in (None, ""):
        return None
    if not isinstance(value, str):
        raise InputValidationError(f"{key} must be an ISO date string")
    try:
        return date.fromisoformat(value)
    except ValueError as exc:
        raise InputValidationError(f"{key} must use YYYY-MM-DD format") from exc

def validate_unique(records, key, label):
    seen=set()
    for index, record in enumerate(records):
        require_mapping(record, f"{label}[{index}]")
        ident=required_text(record,key)
        if ident in seen:
            raise InputValidationError(f"duplicate {key}: {ident}")
        seen.add(ident)
