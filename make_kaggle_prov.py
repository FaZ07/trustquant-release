"""Build Kaggle notebooks for fix_probe.py.

    python make_kaggle_prov.py        # Qwen32B_Kaggle.ipynb (4-bit, PREREG_FAMILIES addendum)
    python make_kaggle_prov.py phi    # Phi_Kaggle.ipynb (fp32 split over 2 T4, OOM re-run)
"""
import base64
import io
import json
import sys
import zipfile

FILES = ["trustvote.py", "pilot.py", "items.py", "quant.py", "fix_probe.py"]


def code_b64():
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for n in FILES:
            info = zipfile.ZipInfo(n, date_time=(2026, 11, 28, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, open(n, "rb").read())
    return base64.b64encode(buf.getvalue()).decode("ascii")


def code(s):
    return {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [],
            "source": s.strip().splitlines(True)}


def run(model, extra=""):
    return code("%%cd /kaggle/working/tq\n!TV_DEVICE=cuda python fix_probe.py --neutral %s--model %s 2>&1 | "
                "grep --line-buffered -v -iE \"warn|deprecat|Loading weights\"" % (extra, model))


CELLS = [
    code("!nvidia-smi --query-gpu=name,memory.total --format=csv"),
    code("import base64, io, os, zipfile\nos.makedirs('/kaggle/working/tq', exist_ok=True)\n"
         "zipfile.ZipFile(io.BytesIO(base64.b64decode('%s'))).extractall('/kaggle/working/tq')\n"
         "print(sorted(os.listdir('/kaggle/working/tq')))" % code_b64()),
    code("!pip -q install transformers==5.6.2 sentence-transformers accelerate bitsandbytes"),
]
PHI = "phi" in sys.argv
CELLS.append(run("microsoft/Phi-3.5-mini-instruct", "--split ") if PHI
             else run("Qwen/Qwen2.5-32B-Instruct", "--4bit "))
NB = {"nbformat": 4, "nbformat_minor": 5, "cells": CELLS,
      "metadata": {"kaggle": {"accelerator": "nvidiaTeslaT4", "isGpuEnabled": True,
                              "isInternetEnabled": True, "language": "python",
                              "sourceType": "notebook", "dataSources": []},
                   "kernelspec": {"name": "python3", "display_name": "Python 3"}}}

if __name__ == "__main__":
    out = "Phi_Kaggle.ipynb" if PHI else "Qwen32B_Kaggle.ipynb"
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(NB, f, indent=1, sort_keys=True)
        f.write("\n")
    print("wrote " + out)
