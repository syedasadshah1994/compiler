from pathlib import Path
from qdk import qsharp

script_dir = Path(__file__).resolve().parent
qsharp_file = script_dir / "example1.qs"

print(f"Loading Q# file: {qsharp_file}")
print(f"File exists: {qsharp_file.exists()}")

qsharp_source = qsharp_file.read_text(encoding="utf-8")

print("\nLoaded Q# source:")
print("----------------")
print(qsharp_source)

qsharp.init(target_profile=qsharp.TargetProfile.Base)

qsharp.eval(qsharp_source)

qir = qsharp.compile("BernsteinVazirani.RunBV()")

output_file = script_dir / "bernstein_vazirani.ll"
output_file.write_text(str(qir), encoding="utf-8")

print(f"\nQIR generated successfully: {output_file}")