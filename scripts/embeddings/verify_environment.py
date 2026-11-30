"""Verify the CPU embedding environment without downloading model files."""

import importlib
import sys
from importlib.metadata import version

from jupyter_client.kernelspec import KernelSpecManager


for module, distribution in (
    ("torch", "torch"),
    ("transformers", "transformers"),
    ("huggingface_hub", "huggingface-hub"),
    ("numpy", "numpy"),
    ("pandas", "pandas"),
    ("matplotlib", "matplotlib"),
    ("seaborn", "seaborn"),
    ("jupyterlab", "jupyterlab"),
    ("ipykernel", "ipykernel"),
    ("nbconvert", "nbconvert"),
):
    importlib.import_module(module)
    print(f"{distribution}=={version(distribution)}")

import torch
from transformers import DistilBertConfig, DistilBertModel

if torch.version.cuda is not None or torch.version.hip is not None:
    raise RuntimeError("Expected a CPU-only build of PyTorch")

config = DistilBertConfig(vocab_size=8, dim=8, hidden_dim=16, n_layers=1, n_heads=2)
model = DistilBertModel(config).eval()
with torch.inference_mode():
    output = model(torch.tensor([[1, 2]])).last_hidden_state
torch.testing.assert_close(output.shape, torch.Size([1, 2, 8]))
if output.device.type != "cpu" or not torch.isfinite(output).all():
    raise RuntimeError("The CPU forward-pass check failed")

kernel = KernelSpecManager().get_kernel_spec("bench-embeddings-001")
if kernel.argv[0] != sys.executable:
    raise RuntimeError("The experiment kernel points to a different Python interpreter")
print(f"Python {sys.version.split()[0]}. CPU forward pass and kernel registration verified.")
