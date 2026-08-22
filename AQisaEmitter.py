class AQISAEmitter:
    def emit(self, items):
        lines = [
            ".aqisa",
            ".version 0.1",
            "",
            ".text"
        ]

        for item in items:
            lines.append(item.emit())

        return "\n".join(lines)