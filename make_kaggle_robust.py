"""Kaggle notebooks for robust.py (PREREG_ROBUST.md).

    python make_kaggle_robust.py    # Robust_A_Kaggle.ipynb (Qwen-1.5B + Phi-3.5) and Robust_B_Kaggle.ipynb (Qwen-32B nf4)
"""
import base64
import io
import json
import zipfile

FILES = ["trustvote.py", "pilot.py", "items.py", "quant.py", "fix_probe.py", "robust.py"]
FILT = " 2>&1 | grep --line-buffered -v -iE \"warn|deprecat|Loading weights|Fetching\""


def code_b64():
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for n in FILES:
            info = zipfile.ZipInfo(n, date_time=(2026, 12, 3, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, open(n, "rb").read())
    return base64.b64encode(buf.getvalue()).decode("ascii")


def code(s):
    return {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [],
            "source": s.strip().splitlines(True)}


def run(model, extra=""):
    return code("%%cd /kaggle/working/tq\n!TV_DEVICE=cuda python robust.py --hf %s %s%s" % (model, extra, FILT))


def nb(runs):
    cells = [code("!nvidia-smi --query-gpu=name,memory.total --format=csv"),
             code("import base64, io, os, zipfile\nos.makedirs('/kaggle/working/tq', exist_ok=True)\n"
                  "zipfile.ZipFile(io.BytesIO(base64.b64decode('%s'))).extractall('/kaggle/working/tq')\n"
                  "print(sorted(os.listdir('/kaggle/working/tq')))" % code_b64()),
             code("!pip -q install transformers==5.6.2 sentence-transformers accelerate bitsandbytes")] + runs
    return {"nbformat": 4, "nbformat_minor": 5, "cells": cells,
            "metadata": {"kaggle": {"accelerator": "nvidiaTeslaT4", "isGpuEnabled": True,
                                    "isInternetEnabled": True, "language": "python",
                                    "sourceType": "notebook", "dataSources": []},
                         "kernelspec": {"name": "python3", "display_name": "Python 3"}}}


if __name__ == "__main__":
    for out, runs in (("Robust_A_Kaggle.ipynb", [run("Qwen/Qwen2.5-1.5B-Instruct"),
                                                 run("microsoft/Phi-3.5-mini-instruct", "--split")]),
                      ("Robust_B_Kaggle.ipynb", [run("Qwen/Qwen2.5-32B-Instruct", "--4bit")])):
        with open(out, "w", encoding="utf-8", newline="\n") as f:
            json.dump(nb(runs), f, indent=1, sort_keys=True)
            f.write("\n")
        print("wrote " + out)
