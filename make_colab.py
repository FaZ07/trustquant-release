"""Build TrustQuant_Colab.ipynb and trustquant_colab.zip (deterministic).

    python make_colab.py
"""
import base64
import io
import json
import zipfile

FILES = ["trustvote.py", "pilot.py", "items.py", "quant.py",
         "PREREG_BUILD.md", "PREREG_FIX.md", "COLAB.md"]


def code_zip():
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for name in FILES:
            info = zipfile.ZipInfo(name, date_time=(2026, 11, 26, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            with open(name, "rb") as src:
                z.writestr(info, src.read())
    return buf.getvalue()


def code_b64():
    return base64.b64encode(code_zip()).decode("ascii")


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

Run the cells top to bottom. The code is embedded in the notebook. With
USE_DRIVE = True, runs resume after a disconnect (finished pieces are saved).
"""),
    code("!nvidia-smi --query-gpu=name,memory.total --format=csv"),
    md("""
**1. Where to work.** Default: the Colab disk (no Google permission needed;
results are lost if the runtime resets, so download them at the end).
Set USE_DRIVE = True to keep work in Google Drive across disconnects.
"""),
    code("""
USE_DRIVE = False
import os
if USE_DRIVE:
    from google.colab import drive
    drive.mount('/content/drive')
    WORK = '/content/drive/MyDrive/trustquant_colab'
else:
    WORK = '/content/trustquant'
os.makedirs(WORK, exist_ok=True); print(WORK)
"""),
    md("**2. Unpack the code** (embedded in this notebook, no upload needed)."),
    code("""
import base64, io, zipfile
CODE = "%s"
zipfile.ZipFile(io.BytesIO(base64.b64decode(CODE))).extractall(WORK)
print(sorted(os.listdir(WORK)))
""" % code_b64()),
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

KAGGLE_CELLS = [
    md("""
# TrustQuant on bigger models (Kaggle)

Same pre-registered TrustVote tests (PREREG_BUILD.md, PREREG_FIX.md) on a
Kaggle T4. Meant for **Save Version -> Save & Run All**: runs in the
background, results land in the Output tab as trustquant_results.zip.
Settings: Accelerator GPU T4, Internet on.
"""),
    code("!nvidia-smi --query-gpu=name,memory.total --format=csv"),
    code("""
import base64, io, os, zipfile
WORK = '/kaggle/working/trustquant'
os.makedirs(WORK, exist_ok=True)
CODE = "%s"
zipfile.ZipFile(io.BytesIO(base64.b64decode(CODE))).extractall(WORK)
print(sorted(os.listdir(WORK)))
""" % code_b64()),
    code("!pip -q install transformers==5.6.2 sentence-transformers"),
    run("Qwen/Qwen2.5-1.5B-Instruct", False),
    run("Qwen/Qwen2.5-1.5B-Instruct", True),
    run("Qwen/Qwen2.5-3B-Instruct", False),
    run("Qwen/Qwen2.5-3B-Instruct", True),
    code("""
import shutil
shutil.make_archive('/kaggle/working/trustquant_results', 'zip', WORK)
print('saved /kaggle/working/trustquant_results.zip')
"""),
]

KAGGLE_NB = {"nbformat": 4, "nbformat_minor": 5, "cells": KAGGLE_CELLS,
             "metadata": {"kaggle": {"accelerator": "nvidiaTeslaT4", "isGpuEnabled": True,
                                     "isInternetEnabled": True, "language": "python",
                                     "sourceType": "notebook", "dataSources": []},
                          "kernelspec": {"name": "python3", "display_name": "Python 3"}}}

if __name__ == "__main__":
    with open("TrustQuant_Kaggle.ipynb", "w", encoding="utf-8", newline="\n") as f:
        json.dump(KAGGLE_NB, f, indent=1, sort_keys=True)
        f.write("\n")
    with open("TrustQuant_Colab.ipynb", "w", encoding="utf-8", newline="\n") as f:
        json.dump(NB, f, indent=1, sort_keys=True)
        f.write("\n")
    with open("trustquant_colab.zip", "wb") as f:
        f.write(code_zip())
    print("wrote TrustQuant_Colab.ipynb and trustquant_colab.zip (%d files)" % len(FILES))
