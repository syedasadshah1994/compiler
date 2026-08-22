from ir import *


class ParallelRegionExtractor:
    """
    Groups independent AQISA quantum instructions into PAR regions.

    Two instructions are parallel if:
    - both are quantum gates
    - they use disjoint qubits
    - neither is MEASURE or RESET
    """

    BARRIER_OPS = {"MEASURE", "RESET"}
    PARAMETERIZED_OPS = {"RX", "RY", "RZ"}

    def extract(self, instructions):
        regions = []
        current_region = []
        used_qubits = set()

        for inst in instructions:
            opcode = inst.opcode.upper()

            if opcode in self.BARRIER_OPS:
                self.flush_region(regions, current_region)
                current_region.clear()
                used_qubits.clear()

                regions.append(inst)
                continue

            qubits = self.get_qubits(inst)

            conflict = bool(used_qubits.intersection(qubits))

            if conflict:
                self.flush_region(regions, current_region)
                current_region.clear()
                used_qubits.clear()

            current_region.append(inst)
            used_qubits.update(qubits)

        self.flush_region(regions, current_region)

        return regions

    def flush_region(self, regions, current_region):
        if not current_region:
            return

        if len(current_region) == 1:
            regions.append(current_region[0])
        else:
            regions.append(
                AQISAParallelRegion(
                    instructions=list(current_region)
                )
            )

    def get_qubits(self, inst):
        opcode = inst.opcode.upper()

        if opcode in self.PARAMETERIZED_OPS:
            return set(inst.operands[1:])

        if opcode == "MEASURE":
            return {inst.operands[0]}

        return set(inst.operands)