from pathlib import Path
import json
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[3]


def main():
    source = (ROOT / "src/server/coa/AscensionShadowfuryShadowCrash.cpp").read_text()
    source = "\n".join(line for line in source.splitlines() if not line.startswith("#include"))
    records = json.loads(Path(__file__).with_name("records.json").read_text())
    values = ",".join("{%s,%s}" % (sid, row["fields"][118]) for sid, row in records.items()
                      if int(sid) in (30283, 30413, 30414, 47846, 47847))
    code = Path(__file__).with_name("harness.cpp").read_text().replace("PRODUCTION", source)
    code = code.replace("SHADOWFURY_RECORDS", values)
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        (root / "test.cpp").write_text(code)
        subprocess.run(["c++", "-std=c++20", "-Wall", "-Wextra", str(root / "test.cpp"),
                        "-o", str(root / "test")], check=True)
        subprocess.run([str(root / "test")], check=True)


if __name__ == "__main__":
    main()
