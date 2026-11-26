"""Build TrustQuant_Colab.ipynb and trustquant_colab.zip (deterministic).

    python make_colab.py
"""
import json
import zipfile

FILES = ["trustvote.py", "pilot.py", "items.py", "quant.py",
         "PREREG_BUILD.md", "PREREG_FIX.md", "COLAB.md"]


def md(text):
    return {"cell_type": "markdown", "metadata": {}, "source": text.strip().splitlines(True)}


def code(text):
    return {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [],
            "source": text.strip().splitlines(True)}


def run(model, v2):
    flag = " --v2" if v2 else ""
    return code("""
%%cd $WORK
!TV_DEVICE=cuda python trustvote.py%s --model %s 2>&1 | grep --line-buffered -v -iE "warn|deprecat|Loading weights"
""" % (flag, model))


CELLS = [
    md("""
# TrustQuant on bigger models

Runs the same pre-registered TrustVote tests (PREREG_BUILD.md, PREREG_FIX.md)
on a free Colab GPU. **Runtime -> Change runtime type -> T4 GPU** first.

Run the cells top to bottom. Each model run is resumable: if Colab
disconnects, run the setup cells again and re-run the same cell; finished
pieces are skipped (they are saved in Google Drive).
"""),
    code("!nvidia-smi --query-gpu=name,memory.total --format=csv"),
    md("**1. Save work in Google Drive** (so a disconnect loses nothing). Approve the Drive pop-up."),
    code("""
from google.colab import drive
drive.mount('/content/drive')
WORK = '/content/drive/MyDrive/trustquant_colab'
import os; os.makedirs(WORK, exist_ok=True); print(WORK)
"""),
    md("**2. Upload `trustquant_colab.zip`** (from your Downloads folder). Only needed the first time."),
    code("""
import os, zipfile
if not os.path.exists(os.path.join(WORK, 'trustvote.py')):
    from google.colab import files
    up = files.upload()
    zipfile.ZipFile(next(iter(up))).extractall(WORK)
print(sorted(os.listdir(WORK)))
"""),
    md("**3. Install** the same transformers version as the laptop run."),
    code("!pip -q install transformers==5.6.2 sentence-transformers"),
    md("**4. Qwen2.5-1.5B** (no login). v1 then v2. Roughly 1 h each on a T4."),
    run("Qwen/Qwen2.5-1.5B-Instruct", False),
    run("Qwen/Qwen2.5-1.5B-Instruct", True),
    md("**5. Qwen2.5-3B** (no login). Needs about 13 GB of GPU memory in fp32; a T4 has 15 GB."),
    run("Qwen/Qwen2.5-3B-Instruct", False),
    run("Qwen/Qwen2.5-3B-Instruct", True),
    md("""
**6. Optional: Llama-3.2-1B** (gated). Accept the licence on its Hugging Face
page, then log in with your own token when the box appears.
"""),
    code("from huggingface_hub import login; login()"),
    run("meta-llama/Llama-3.2-1B-Instruct", False),
    run("meta-llama/Llama-3.2-1B-Instruct", True),
    md("**7. Download the results** and put the zip in the laptop's `trustquant` folder."),
    code("""
import shutil
shutil.make_archive('/content/trustquant_results', 'zip', WORK)
from google.colab import files; files.download('/content/trustquant_results.zip')
"""),
]

NB = {"nbformat": 4, "nbformat_minor": 5, "cells": CELLS,
      "metadata": {"accelerator": "GPU", "colab": {"provenance": []},
                   "kernelspec": {"name": "python3", "display_name": "Python 3"}}}

if __name__ == "__main__":
    with open("TrustQuant_Colab.ipynb", "w", encoding="utf-8", newline="\n") as f:
        json.dump(NB, f, indent=1, sort_keys=True)
        f.write("\n")
    with zipfile.ZipFile("trustquant_colab.zip", "w", zipfile.ZIP_DEFLATED) as z:
        for name in FILES:
            info = zipfile.ZipInfo(name, date_time=(2026, 11, 26, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            with open(name, "rb") as src:
                z.writestr(info, src.read())
    print("wrote TrustQuant_Colab.ipynb and trustquant_colab.zip (%d files)" % len(FILES))
