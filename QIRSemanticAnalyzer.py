from Semantic import *

class QIRSemanticAnalyzer:
    """
    Semantic analysis for a QIR-to-AQISA lowering pipeline.

    Checks:
    - supported QIR quantum operations
    - correct number of qubit operands
    - correct number of parameters
    - measurement result correctness
    - repeated qubit use in same instruction
    """

    SUPPORTED_OPS = {
        "h":    {"qubits": 1, "params": 0, "results": 0},
        "x":    {"qubits": 1, "params": 0, "results": 0},
        "y":    {"qubits": 1, "params": 0, "results": 0},
        "z":    {"qubits": 1, "params": 0, "results": 0},
        "s":    {"qubits": 1, "params": 0, "results": 0},
        "t":    {"qubits": 1, "params": 0, "results": 0},

        "rx":   {"qubits": 1, "params": 1, "results": 0},
        "ry":   {"qubits": 1, "params": 1, "results": 0},
        "rz":   {"qubits": 1, "params": 1, "results": 0},

        "cx":   {"qubits": 2, "params": 0, "results": 0},
        "ccx": {"qubits": 3, "params": 0, "results": 0},
        "cz":   {"qubits": 2, "params": 0, "results": 0},
        "swap": {"qubits": 2, "params": 0, "results": 0},

        "mz":   {"qubits": 1, "params": 0, "results": 1},
        "reset": {"qubits": 1, "params": 0, "results": 0},
    }

    def analyze(self, instructions: List[QIRInstruction]) -> SemanticReport:
        errors: List[SemanticError] = []
        warnings: List[SemanticWarning] = []

        measured_results = set()

        for inst in instructions:
            opcode = inst.opcode.lower()

            if opcode not in self.SUPPORTED_OPS:
                errors.append(
                    SemanticError(
                        inst.line_no,
                        f"Unsupported QIR operation '{inst.opcode}'",
                        inst.raw
                    )
                )
                continue

            spec = self.SUPPORTED_OPS[opcode]

            if len(inst.qubits) != spec["qubits"]:
                errors.append(
                    SemanticError(
                        inst.line_no,
                        f"Operation '{opcode}' expects {spec['qubits']} qubit operand(s), "
                        f"but got {len(inst.qubits)}",
                        inst.raw
                    )
                )

            if len(inst.params) != spec["params"]:
                errors.append(
                    SemanticError(
                        inst.line_no,
                        f"Operation '{opcode}' expects {spec['params']} parameter(s), "
                        f"but got {len(inst.params)}",
                        inst.raw
                    )
                )

            if len(inst.results) != spec["results"]:
                errors.append(
                    SemanticError(
                        inst.line_no,
                        f"Operation '{opcode}' expects {spec['results']} result value(s), "
                        f"but got {len(inst.results)}",
                        inst.raw
                    )
                )

            if len(inst.qubits) != len(set(inst.qubits)):
                errors.append(
                    SemanticError(
                        inst.line_no,
                        f"Same qubit used more than once in operation '{opcode}'",
                        inst.raw
                    )
                )

            if opcode == "mz":
                result = inst.results[0] if inst.results else None
                if result:
                    if result in measured_results:
                        warnings.append(
                            SemanticWarning(
                                inst.line_no,
                                f"Measurement result '{result}' is overwritten",
                                inst.raw
                            )
                        )
                    measured_results.add(result)

        return SemanticReport(
            valid=len(errors) == 0,
            errors=errors,
            warnings=warnings
        )

