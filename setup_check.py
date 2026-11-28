#!/usr/bin/env python
"""Environment health check: Python, packages, Times New Roman, LaTeX toolchain, GPU, APIs.

Exit code 0 when every REQUIRED item passes; optional items only print a warning.
"""

from __future__ import annotations

import importlib
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

REQUIRED_PY = ["numpy", "matplotlib", "scipy", "docx", "pymupdf"]
OPTIONAL_PY = {"psutil": "idle detection", "chromadb": "vector RAG store (JSONL fallback)",
               "torch": "LoRA-DPO training", "transformers": "training", "peft": "training",
               "trl": "training", "datasets": "training", "bitsandbytes": "4-bit training"}
TOOLS = {"pdflatex": True, "bibtex": True, "chktex": True, "kpsewhich": True, "biber": False,
         "git": True, "gh": False}
LATEX_PKGS = ["booktabs.sty", "threeparttable.sty", "colortbl.sty", "tabularx.sty",
              "placeins.sty", "xcolor.sty", "newtxtext.sty", "siunitx.sty", "authblk.sty",
              "elsarticle.cls", "IEEEtran.cls"]
OK, BAD, WARN = "[ ok ]", "[FAIL]", "[warn]"


def check() -> int:
    failures = 0
    print(f"Python {sys.version.split()[0]}")
    if tuple(int(x) for x in sys.version.split()[0].split(".")[:2]) < (3, 12):
        print(f"{BAD} Python >= 3.12 required")
        failures += 1
    for mod in REQUIRED_PY:
        try:
            importlib.import_module(mod)
            print(f"{OK} {mod}")
        except Exception as exc:  # noqa: BLE001 - broken installs raise more than ImportError
            print(f"{BAD} {mod}: {exc.__class__.__name__}: {str(exc).splitlines()[0][:80]}")
            failures += 1
    for mod, why in OPTIONAL_PY.items():
        try:
            importlib.import_module(mod)
            print(f"{OK} {mod}")
        except Exception:  # noqa: BLE001
            print(f"{WARN} {mod} missing ({why})")
    try:
        from matplotlib import font_manager

        names = {f.name for f in font_manager.fontManager.ttflist}
        if "Times New Roman" in names:
            print(f"{OK} Times New Roman available to Matplotlib")
        else:
            alt = next((n for n in ("Times", "Nimbus Roman", "TeX Gyre Termes") if n in names),
                       None)
            print(f"{BAD} Times New Roman not found" + (f" (fallback: {alt})" if alt else "")
                  + "; install it (Linux: ttf-mscorefonts-installer) and delete the Matplotlib "
                  "font cache")
            failures += 1
    except Exception as exc:  # noqa: BLE001
        print(f"{BAD} font check failed: {exc}")
        failures += 1
    for tool, required in TOOLS.items():
        path = shutil.which(tool)
        if path:
            print(f"{OK} {tool}: {path}")
        else:
            print(f"{BAD if required else WARN} {tool} not on PATH")
            failures += required
    if shutil.which("kpsewhich"):
        for pkg in LATEX_PKGS:
            r = subprocess.run(["kpsewhich", pkg], capture_output=True, text=True)
            if r.stdout.strip():
                print(f"{OK} {pkg}")
            else:
                print(f"{WARN} {pkg} not found (MiKTeX installs on first use; TeX Live: tlmgr "
                      "install)")
    try:
        import torch

        if torch.cuda.is_available():
            print(f"{OK} CUDA available: {torch.cuda.get_device_name(0)}")
        else:
            print(f"{WARN} CUDA not available (training step prepares data only)")
    except Exception:  # noqa: BLE001
        print(f"{WARN} torch not installed: `pip install -e .[train]` on a GPU machine")
    print()
    print("REQUIRED CHECKS PASS" if not failures else f"{failures} required check(s) failed")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(check())
