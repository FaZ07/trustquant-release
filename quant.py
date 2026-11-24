"""Simulated weight-only quantization.

Round-to-nearest, symmetric, per-block absmax scale along the input
dimension, block 32 -- the block layout llama.cpp uses for Q8_0 / Q4_0.
Weights are quantized and immediately dequantized back to fp32, so the
model runs unchanged but carries exactly the rounding error a low-bit
model would. This is simulated quantization, not low-bit kernels.
"""
import torch

# name -> (bits, block). q4g128 mimics the common GPTQ/AWQ group-128 layout:
# same 4 bits, coarser scales, more rounding error than q4 (block 32).
PRECISIONS = {"fp32": None, "q8": (8, 32), "q4": (4, 32), "q4g128": (4, 128)}
BLOCK = 32


def fake_quant_(w, bits, block=BLOCK):
    out_f, in_f = w.shape
    if in_f % block:
        raise ValueError("in_features %d not divisible by block %d" % (in_f, block))
    qmax = 2 ** (bits - 1) - 1
    wb = w.reshape(out_f, in_f // block, block)
    scale = wb.abs().amax(dim=-1, keepdim=True) / qmax
    scale = torch.where(scale == 0, torch.ones_like(scale), scale)
    q = torch.clamp(torch.round(wb / scale), -qmax, qmax)
    w.copy_((q * scale).reshape(out_f, in_f))
    return w


def quantize_model(model, bits, block=BLOCK):
    """Quantize every nn.Linear inside the transformer blocks. Embeddings and
    the LM head are left in fp32. Returns the number of tensors quantized."""
    n = 0
    with torch.no_grad():
        for layer in model.model.layers:
            for mod in layer.modules():
                if isinstance(mod, torch.nn.Linear):
                    fake_quant_(mod.weight.data, bits, block)
                    n += 1
    return n
