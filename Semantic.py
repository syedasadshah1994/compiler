from dataclasses import dataclass, field
from typing import List, Dict, Optional


@dataclass
class QIRInstruction:
    opcode: str
    qubits: List[str]
    results: List[str] = field(default_factory=list)
    params: List[str] = field(default_factory=list)
    line_no: int = -1
    raw: str = ""


@dataclass
class SemanticError:
    line_no: int
    message: str
    instruction: str


@dataclass
class SemanticWarning:
    line_no: int
    message: str
    instruction: str


@dataclass
class SemanticReport:
    valid: bool
    errors: List[SemanticError]
    warnings: List[SemanticWarning]
