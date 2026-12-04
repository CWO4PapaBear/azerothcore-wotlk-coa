from pathlib import Path
import subprocess
import tempfile

root = Path(__file__).resolve().parents[3]
text = (root / "src/server/coa/Area52FeaturedRewardValidation.h").read_text()
validator = text[text.index("inline void FeaturedMountSpells("):text.rindex("\n}\n#endif")]
source = Path(__file__).with_name("harness.cpp").read_text().replace("NATIVE_VALIDATOR", validator)
with tempfile.TemporaryDirectory() as directory:
    path = Path(directory)
    (path / "test.cpp").write_text(source)
    subprocess.run(["g++", "-std=c++20", "-O2", "-Wall", "-Wextra", "-Werror",
        "-I", str(root / "src/server/coa"), str(path / "test.cpp"), "-o", str(path / "test")], check=True)
    subprocess.run([str(path / "test")], check=True)
