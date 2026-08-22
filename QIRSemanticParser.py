import re
from typing import List
from Semantic import *


class QIRParser:
    """
    Parser for Microsoft QDK-generated QIR instructions.

    Supported operand forms include:
    - Static-profile qubits/results:
        %Qubit* inttoptr (i64 0 to %Qubit*)
        %Result* inttoptr (i64 0 to %Result*)
    - SSA operands:
        %Qubit* %q0
        %Result* %r0
    - SSA-returned measurement results:
        %result = call %Result* @__quantum__qis__mz__body(...)
    - Multi-line QIR call instructions.
    """

    QIS_PATTERN = re.compile(
        r"(?:([%\w.$-]+)\s*=\s*)?"
        r"call\s+(?:void|%Result\*)\s+"
        r"@__quantum__qis__([a-zA-Z0-9_]+)__body"
        r"\s*\((.*)\)",
        re.DOTALL,
    )

    STATIC_QUBIT_PATTERN = re.compile(
        r"%Qubit\*\s+inttoptr\s*"
        r"\(\s*i64\s+(-?\d+)\s+to\s+%Qubit\*\s*\)"
    )

    STATIC_RESULT_PATTERN = re.compile(
        r"%Result\*\s+inttoptr\s*"
        r"\(\s*i64\s+(-?\d+)\s+to\s+%Result\*\s*\)"
    )

    SSA_QUBIT_PATTERN = re.compile(
        r"%Qubit\*\s+(%(?!Qubit\b)[\w.$-]+)"
    )

    SSA_RESULT_PATTERN = re.compile(
        r"%Result\*\s+(%(?!Result\b)[\w.$-]+)"
    )

    DOUBLE_PARAM_PATTERN = re.compile(
        r"\bdouble\s+"
        r"([-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?|"
        r"0x[0-9A-Fa-f]+)"
    )

    def parse(self, qir_text: str) -> List[QIRInstruction]:
        instructions: List[QIRInstruction] = []

        for line_no, raw_call in self._collect_qis_calls(qir_text):
            match = self.QIS_PATTERN.search(raw_call)

            if not match:
                continue

            result_var, opcode, args = match.groups()
            opcode = self._normalize_opcode(opcode)

            qubits = self._extract_qubits(args)
            params = self._extract_params(args)
            results = self._extract_results(args, result_var)

            instructions.append(
                QIRInstruction(
                    opcode=opcode,
                    qubits=qubits,
                    results=results,
                    params=params,
                    line_no=line_no,
                    raw=" ".join(raw_call.split()),
                )
            )

        return instructions


    @staticmethod
    def _normalize_opcode(opcode: str) -> str:
        """
        Normalize QDK operation names to the semantic analyzer vocabulary.
        Microsoft Base Profile QIR commonly uses `m`, while the existing
        analyzer represents measurement as `mz`.
        """
        normalized = opcode.lower()
        return "mz" if normalized == "m" else normalized

    def _collect_qis_calls(self, qir_text: str):
        """
        Collect complete QIS call instructions, including calls spread across
        multiple physical lines. The returned line number is the first line
        of the call.
        """
        lines = qir_text.splitlines()
        index = 0

        while index < len(lines):
            line = lines[index]

            if (
                "@__quantum__qis__" not in line
                or "call" not in line
                or line.lstrip().startswith("declare ")
            ):
                index += 1
                continue

            start_line = index + 1
            buffer = [line.strip()]
            balance = self._parenthesis_balance(line)
            index += 1

            while balance > 0 and index < len(lines):
                next_line = lines[index]
                buffer.append(next_line.strip())
                balance += self._parenthesis_balance(next_line)
                index += 1

            yield start_line, " ".join(buffer)

    @staticmethod
    def _parenthesis_balance(text: str) -> int:
        return text.count("(") - text.count(")")

    def _extract_qubits(self, args: str) -> List[str]:
        """
        Preserve operand order while supporting both static inttoptr operands
        and SSA qubit variables.
        """
        matches = []

        for match in self.STATIC_QUBIT_PATTERN.finditer(args):
            matches.append((match.start(), f"q{match.group(1)}"))

        for match in self.SSA_QUBIT_PATTERN.finditer(args):
            matches.append((match.start(), match.group(1)))

        matches.sort(key=lambda item: item[0])
        return [operand for _, operand in matches]

    def _extract_results(
        self,
        args: str,
        result_var: str | None,
    ) -> List[str]:
        """
        Extract result operands passed as arguments and include an SSA result
        returned by the QIR call when present.
        """
        matches = []

        for match in self.STATIC_RESULT_PATTERN.finditer(args):
            matches.append((match.start(), f"r{match.group(1)}"))

        for match in self.SSA_RESULT_PATTERN.finditer(args):
            matches.append((match.start(), match.group(1)))

        matches.sort(key=lambda item: item[0])
        results = [operand for _, operand in matches]

        if result_var and result_var not in results:
            results.append(result_var)

        return results

    def _extract_params(self, args: str) -> List[str]:
        return self.DOUBLE_PARAM_PATTERN.findall(args)