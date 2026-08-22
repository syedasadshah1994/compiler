from ir import *


class QIRNormalizer:
    """
    Converts QIR operations into normalized compiler IR.

    Examples:
    mz      -> MEASURE
    cnot    -> CX
    lowercase opcodes -> uppercase opcodes
    """

    OPCODE_MAP = {
        "h": "H",
        "x": "X",
        "y": "Y",
        "z": "Z",
        "s": "S",
        "t": "T",

        "rx": "RX",
        "ry": "RY",
        "rz": "RZ",

        "cx": "CX",
        "cnot": "CX",
        "ccx": "CCX",
        "cz": "CZ",
        "swap": "SWAP",

        "mz": "MEASURE",
        "reset": "RESET",
    }

    def normalize(self, instructions):
        normalized = []

        for inst in instructions:
            opcode = inst.opcode.lower()

            if opcode in self.OPCODE_MAP:
                normalized_opcode = self.OPCODE_MAP[opcode]
            else:
                normalized_opcode = opcode.upper()

            normalized_inst = QIRInstruction(
                opcode=normalized_opcode,
                qubits=inst.qubits,
                results=inst.results,
                params=inst.params,
                line_no=inst.line_no,
                raw=inst.raw
            )

            normalized.append(normalized_inst)

        return normalized