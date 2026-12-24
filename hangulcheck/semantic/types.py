from dataclasses import dataclass
from enum import Enum


class Status(str, Enum):
    PASS = "pass"
    FAIL = "fail"
    UNKNOWN = "unknown"


@dataclass(frozen=True)
class SemanticToken:
    value: int
    unit: str


@dataclass(frozen=True)
class ValidationResult:
    status: Status
    reason: str
