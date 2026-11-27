"""Build Provenance_Kaggle.ipynb: fix_probe.py on Qwen2.5 1.5B and 3B (T4)."""
import base64
import io
import json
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


def run(model):
    return code("%%cd /kaggle/working/tq\n!TV_DEVICE=cuda python fix_probe.py --neutral --model %s 2>&1 | "
                "grep --line-buffered -v -iE \"warn|deprecat|Loading weights\"" % model)


CELLS = [
    code("!nvidia-smi --query-gpu=name,memory.total --format=csv"),
    code("import base64, io, os, zipfile\nos.makedirs('/kaggle/working/tq', exist_ok=True)\n"
         "zipfile.ZipFile(io.BytesIO(base64.b64decode('%s'))).extractall('/kaggle/working/tq')\n"
         "print(sorted(os.listdir('/kaggle/working/tq')))" % code_b64()),
    code("!pip -q install transformers==5.6.2 sentence-transformers"),
    run("Qwen/Qwen2.5-0.5B-Instruct"),
    run("Qwen/Qwen2.5-1.5B-Instruct"),
    run("Qwen/Qwen2.5-3B-Instruct"),
]
NB = {"nbformat": 4, "nbformat_minor": 5, "cells": CELLS,
      "metadata": {"kaggle": {"accelerator": "nvidiaTeslaT4", "isGpuEnabled": True,
                              "isInternetEnabled": True, "language": "python",
                              "sourceType": "notebook", "dataSources": []},
                   "kernelspec": {"name": "python3", "display_name": "Python 3"}}}

if __name__ == "__main__":
    with open("Provenance_P2_Kaggle.ipynb", "w", encoding="utf-8", newline="\n") as f:
        json.dump(NB, f, indent=1, sort_keys=True)
        f.write("\n")
    print("wrote Provenance_Kaggle.ipynb")
