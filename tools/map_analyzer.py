import re
import sys
from pathlib import Path

def parse_gcc_map(map_path: Path):
    content = map_path.read_text(encoding="utf-8", errors="ignore")
    # Matches standard GNU ld section summaries like: .text 0x0000000000001000 0x240
    pattern = re.compile(r"^\s*(\.(?:text|data|bss|rodata))\s+(0x[0-9a-fA-F]+)\s+(0x[0-9a-fA-F]+)", re.MULTILINE)
    
    totals = {".text": 0, ".rodata": 0, ".data": 0, ".bss": 0}
    for match in pattern.finditer(content):
        sec, _, size_hex = match.groups()
        totals[sec] += int(size_hex, 16)

    print(f"=== Linker Map Summary: {map_path.name} ===")
    for sec, size in totals.items():
        print(f"  {sec:<10}: {size:>6} bytes")
    print(f"  Flash Est. (.text + .rodata + .data): {totals['.text'] + totals['.rodata'] + totals['.data']} bytes")
    print(f"  RAM Est.   (.data + .bss)           : {totals['.data'] + totals['.bss']} bytes")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 tools/map_analyzer.py <path_to_map_file>")
        sys.exit(1)
    parse_gcc_map(Path(sys.argv[1]))
