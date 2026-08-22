import re
from dataclasses import dataclass
from typing import List, Optional


@dataclass
class QIRInstruction:
    opcode: str
    qubits: List[str]
    results: List[str]
    params: List[str]


@dataclass
class AQISAInstruction:
    opcode: str
    operands: List[str]
    comment: Optional[str] = None

    def emit(self) -> str:
        ops = ", ".join(self.operands)
        line = f"{self.opcode} {ops}" if ops else self.opcode
        if self.comment:
            line += f"    ; {self.comment}"
        return line


class QIRParser:
    """
    Very small QIR parser for QIS calls such as:
      call void @__quantum__qis__h__body(%Qubit* %q0)
      call void @__quantum__qis__cx__body(%Qubit* %q0, %Qubit* %q1)
      %r = call %Result* @__quantum__qis__mz__body(%Qubit* %q0)
    """

    QIS_PATTERN = re.compile(
        r"(?:([\%\w\d]+)\s*=\s*)?"
        r"call\s+(?:void|%Result\*)\s+"
        r"@__quantum__qis__([a-zA-Z0-9_]+)__body"
        r"\((.*?)\)"
    )

    def parse(self, qir_text: str) -> List[QIRInstruction]:
        instructions = []

        for line in qir_text.splitlines():
            line = line.strip()
            match = self.QIS_PATTERN.search(line)
            if not match:
                continue

            result_var, opcode, args = match.groups()

            qubits = re.findall(r"%Qubit\*\s+([%\w\d]+)", args)
            params = re.findall(r"double\s+([-\d.eE]+)", args)

            results = []
            if result_var:
                results.append(result_var)

            instructions.append(
                QIRInstruction(
                    opcode=opcode.lower(),
                    qubits=qubits,
                    results=results,
                    params=params
                )
            )

        return instructions


class QIRNormalizer:
    def normalize(self, instructions: List[QIRInstruction]) -> List[QIRInstruction]:
        normalized = []

        for inst in instructions:
            opcode = inst.opcode

            # QIR often uses mz for Z-basis measurement.
            if opcode == "mz":
                opcode = "measure"

            normalized.append(
                QIRInstruction(
                    opcode=opcode.upper(),
                    qubits=inst.qubits,
                    results=inst.results,
                    params=inst.params
                )
            )

        return normalized


class AQISALowerer:
    """
    Lowers normalized QIR operations into AQISA instructions.
    AQISA here is your abstract quantum ISA.
    """

    GATE_MAP = {
        "H": "H",
        "X": "X",
        "Y": "Y",
        "Z": "Z",
        "S": "S",
        "T": "T",
        "RX": "RX",
        "RY": "RY",
        "RZ": "RZ",
        "CX": "CX",
        "CCX": "CCX",
        "CNOT": "CX",
        "CZ": "CZ",
        "SWAP": "SWAP",
        "RESET": "RESET",
        "MEASURE": "MEASURE",
    }

    def lower(self, instructions: List[QIRInstruction]) -> List[AQISAInstruction]:
        aqisa = []

        for inst in instructions:
            opcode = self.GATE_MAP.get(inst.opcode)

            if opcode is None:
                aqisa.append(
                    AQISAInstruction(
                        opcode="UNSUPPORTED",
                        operands=[inst.opcode],
                        comment="Needs custom lowering rule"
                    )
                )
                continue

            operands = []

            if inst.params:
                operands.extend(inst.params)

            operands.extend(inst.qubits)

            if inst.results:
                operands.extend(inst.results)

            aqisa.append(AQISAInstruction(opcode, operands))

        return aqisa


class AQISAEmitter:
    def emit(self, instructions: List[AQISAInstruction]) -> str:
        lines = [
            ".aqisa",
            ".version 0.1",
            "",
            ".text",
        ]

        for inst in instructions:
            lines.append(inst.emit())

        return "\n".join(lines)


class QIRToAQISACompiler:
    def __init__(self):
        self.parser = QIRParser()
        self.normalizer = QIRNormalizer()
        self.lowerer = AQISALowerer()
        self.emitter = AQISAEmitter()

    def compile(self, qir_text: str) -> str:
        qir_insts = self.parser.parse(qir_text)
        print(qir_insts)
        normalized = self.normalizer.normalize(qir_insts)
        print(normalized)

        aqisa = self.lowerer.lower(normalized)
        print(aqisa)
        return self.emitter.emit(aqisa)


if __name__ == "__main__":
    qir = """
    call void @__quantum__qis__h__body(%Qubit* %q0)
    call void @__quantum__qis__cx__body(%Qubit* %q0, %Qubit* %q1)
    %r0 = call %Result* @__quantum__qis__mz__body(%Qubit* %q1)
    call void @__quantum__qis__reset__body(%Qubit* %q1)
    """

    compiler = QIRToAQISACompiler()
    print(compiler.compile(qir))