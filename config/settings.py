import os
from dataclasses import dataclass
@dataclass(frozen=True)
class Settings:
    log_level: str = "INFO"
    @classmethod
    def from_environment(cls):
        value=os.getenv("SUPPLY_CHAIN_LOG_LEVEL","INFO").upper()
        if value not in {"DEBUG","INFO","WARNING","ERROR","CRITICAL"}: value="INFO"
        return cls(log_level=value)
