# Replicating TrustVote on bigger models (Google Colab)

**Easiest path:** open `TrustQuant_Colab.ipynb` in Colab (File -> Upload notebook),
pick a T4 GPU, run the cells top to bottom, upload `trustquant_colab.zip` when asked.
Both are built by `python make_colab.py`. The manual cells below do the same.

The laptop (8 GB RAM, CPU) can only run Qwen2.5-0.5B. These cells run the
same pre-registered test (PREREG_BUILD.md, same seeds, same rules) on a free
Colab T4 GPU. Each model takes roughly 1-2 hours.

Upload the `trustquant` folder (or push it to GitHub and clone), then run:

```python
# Cell 1: setup
!pip -q install "transformers>=4.45" sentence-transformers
%cd /content/trustquant
import os; os.environ["TV_DEVICE"] = "cuda"
```

```python
# Cell 2: Qwen2.5-1.5B-Instruct (no login needed)
!TV_DEVICE=cuda python trustvote.py --model Qwen/Qwen2.5-1.5B-Instruct
```

```python
# Cell 3: Llama-3.2-1B-Instruct (gated: accept the licence on its Hugging Face
# page first, then log in with your own token in Colab)
from huggingface_hub import login; login()
!TV_DEVICE=cuda python trustvote.py --model meta-llama/Llama-3.2-1B-Instruct
```

```python
# Cell 4: TrustVote v2 (PREREG_FIX.md) on the same models
!TV_DEVICE=cuda python trustvote.py --v2 --model Qwen/Qwen2.5-1.5B-Instruct
!TV_DEVICE=cuda python trustvote.py --v2 --model meta-llama/Llama-3.2-1B-Instruct
```

Each v1 run writes `build_<model>/dev.json` (v2: `build_v2_<model>/`), `test_fp32.json`, `test_q4.json` and
`RESULTS.md`. Download those folders and put them back into the repo.

Notes:
- Candidate answers must have equal token length per tokenizer, so each model
  gets its own item set from the same seeds (declared in PREREG_BUILD.md limits).
- `--check` compares against the CPU-only pilot scorer; skip it on GPU.
- GPU fp32 kernels differ slightly from CPU, so the last digit of log-probs can
  differ from a CPU rerun; verdicts use accuracies.
