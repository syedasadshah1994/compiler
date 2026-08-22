from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class QIRInstruction:
    opcode: str
    qubits: List[str] = field(default_factory=list)
    results: List[str] = field(default_factory=list)
    params: List[str] = field(default_factory=list)
    line_no: int = -1
    raw: str = ""


@dataclass
class AQISAInstruction:
    opcode: str
    operands: List[str] = field(default_factory=list)
    comment: Optional[str] = None

    def emit(self) -> str:
        ops = ", ".join(self.operands)
        line = f"{self.opcode} {ops}" if ops else self.opcode

        if self.comment:
            line += f"    ; {self.comment}"

        return line


@dataclass
class AQISAParallelRegion:
    instructions: List[AQISAInstruction] = field(default_factory=list)
    sync: bool = True

    def emit(self) -> str:
        lines = ["PAR {"]
        for inst in self.instructions:
            lines.append(f"  {inst.emit()}")
        lines.append("}")

        if self.sync:
            lines.append("SYNC")

        return "\n".join(lines)