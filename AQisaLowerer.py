from ir import *


class AQISALowerer:
    """
    Lowers normalized QIR instructions into AQISA instructions.
    Input opcodes should already be normalized:
    H, X, Y, Z, RX, RY, RZ, CX, CZ, SWAP, MEASURE, RESET
    """

    SUPPORTED_OPS = {
        "H", "X", "Y", "Z", "S", "T",
        "RX", "RY", "RZ",
        "CX", "CCX","CZ", "SWAP",
        "MEASURE", "RESET"
    }

    def lower(self, instructions):
        aqisa_instructions = []

        for inst in instructions:
            opcode = inst.opcode.upper()

            if opcode not in self.SUPPORTED_OPS:
                aqisa_instructions.append(
                    AQISAInstruction(
                        opcode="UNSUPPORTED",
                        operands=[opcode],
                        comment=f"Cannot lower QIR operation from line {inst.line_no}"
                    )
                )
                continue

            if opcode in {"RX", "RY", "RZ"}:
                lowered = self.lower_rotation(inst)

            elif opcode == "MEASURE":
                lowered = self.lower_measure(inst)

            elif opcode == "RESET":
                lowered = self.lower_reset(inst)

            else:
                lowered = self.lower_gate(inst)

            aqisa_instructions.append(lowered)

        return aqisa_instructions

    def lower_gate(self, inst):
        """
        Lower normal quantum gates:
        H q0
        CX q0, q1
        """
        return AQISAInstruction(
            opcode=inst.opcode,
            operands=inst.qubits,
            comment=f"lowered from QIR line {inst.line_no}"
        )

    def lower_rotation(self, inst):
        """
        Lower parameterized rotation:
        RZ theta, q0
        """
        theta = inst.params[0] if inst.params else "0.0"

        operands = [theta] + inst.qubits

        return AQISAInstruction(
            opcode=inst.opcode,
            operands=operands,
            comment=f"rotation lowered from QIR line {inst.line_no}"
        )

    def lower_measure(self, inst):
        """
        Lower measurement:
        MEASURE q0, r0
        """
        qubit = inst.qubits[0] if inst.qubits else "UNKNOWN_QUBIT"
        result = inst.results[0] if inst.results else "UNKNOWN_RESULT"

        return AQISAInstruction(
            opcode="MEASURE",
            operands=[qubit, result],
            comment=f"measurement lowered from QIR line {inst.line_no}"
        )

    def lower_reset(self, inst):
        """
        Lower reset:
        RESET q0
        """
        qubit = inst.qubits[0] if inst.qubits else "UNKNOWN_QUBIT"

        return AQISAInstruction(
            opcode="RESET",
            operands=[qubit],
            comment=f"reset lowered from QIR line {inst.line_no}"
        )