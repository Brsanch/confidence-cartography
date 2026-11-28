"""Core confidence extraction engine for causal language models."""

from __future__ import annotations

import gc
import torch
import numpy as np
from transformers import AutoModelForCausalLM, AutoTokenizer
from typing import Optional

from .schema import TokenAnalysis, ConfidenceRecord
from .utils import get_device


# ---------------------------------------------------------------------------
# Model singleton
# ---------------------------------------------------------------------------

_model = None
_tokenizer = None
_device = None
_current_revision = None
_current_model_name = None
_current_dtype = None


def load_model(
    model_name: str = "EleutherAI/pythia-160m",
    revision: str = "main",
    device: Optional[torch.device] = None,
    dtype: Optional[torch.dtype] = None,
) -> tuple:
    """Load model and tokenizer. Caches globally (singleton pattern).

    Reloads if model_name, revision, device, or dtype changes.
    The dtype parameter controls model weight precision:
      - None → torch.float32 (default, safest)
      - torch.float16 → faster inference, fine because softmax/entropy
        analysis already upcasts to float32 on CPU.
    """
    global _model, _tokenizer, _device, _current_revision, _current_model_name, _current_dtype

    target_device = device or get_device()
    use_dtype = dtype or torch.float32

    if (_model is not None
            and _current_model_name == model_name
            and _current_revision == revision
            and _device == target_device
            and _current_dtype == use_dtype):
        return _model, _tokenizer, _device

    # If switching models, unload first to free memory
    if _model is not None:
        unload_model()

    _device = target_device
    print(f"Loading {model_name} (revision={revision}, dtype={use_dtype}) on {_device}...")

    _tokenizer = AutoTokenizer.from_pretrained(model_name, revision=revision)
    # Set pad token only if the model doesn't already have one configured
    # (Pythia needs this; Qwen/Llama/etc. already set their own pad tokens)
    if _tokenizer.pad_token is None:
        _tokenizer.pad_token = _tokenizer.eos_token

    try:
        _model = AutoModelForCausalLM.from_pretrained(
            model_name,
            revision=revision,
            torch_dtype=use_dtype,
        ).to(_device)
    except OSError:
        # Some older checkpoints only have pytorch_model.bin, not safetensors
        _model = AutoModelForCausalLM.from_pretrained(
            model_name,
            revision=revision,
            torch_dtype=use_dtype,
            use_safetensors=False,
        ).to(_device)
    _model.eval()
    _current_revision = revision
    _current_model_name = model_name
    _current_dtype = use_dtype

    print(f"  Loaded. Vocab={_tokenizer.vocab_size}, Device={_device}")
    return _model, _tokenizer, _device


def unload_model():
    """Free the cached model (useful when switching models/checkpoints)."""
    global _model, _tokenizer, _device, _current_revision, _current_model_name, _current_dtype
    _model = None
    _tokenizer = None
    _device = None
    _current_revision = None
    _current_model_name = None
    _current_dtype = None
    gc.collect()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
    if hasattr(torch, "mps") and hasattr(torch.mps, "empty_cache"):
        torch.mps.empty_cache()


# ---------------------------------------------------------------------------
# Teacher-forced analysis of fixed text
# ---------------------------------------------------------------------------

@torch.no_grad()
def analyze_fixed_text(
    text: str,
    category: str = "",
    label: str = "",
    model_name: str = "EleutherAI/pythia-160m",
    revision: str = "main",
    top_k: int = 5,
    dtype: Optional[torch.dtype] = None,
) -> ConfidenceRecord:
    """
    Teacher-forced confidence analysis of fixed text.

    Feed the entire text through the model in one forward pass.
    At each position t, the model outputs a distribution over the next token.
    We measure how much probability it assigns to the ACTUAL token at position t+1.

    Returns a ConfidenceRecord with per-token analysis.
    """
    model, tokenizer, device = load_model(model_name, revision, dtype=dtype)

    # Tokenize
    inputs = tokenizer(text, return_tensors="pt").to(device)
    input_ids = inputs["input_ids"]          # shape: (1, seq_len)
    seq_len = input_ids.shape[1]

    if seq_len < 2:
        raise ValueError(f"Text too short ({seq_len} tokens): '{text}'")

    # Forward pass -- get logits for all positions
    outputs = model(**inputs)
    logits = outputs.logits                  # shape: (1, seq_len, vocab_size)

    # We analyze positions 0..seq_len-2:
    #   logits[0, t, :] predicts token at position t+1
    #   actual token at t+1 is input_ids[0, t+1]
    #
    # So we have (seq_len - 1) analysis points.

    # Vectorized per-position probability, rank (O(V) instead of O(V log V) argsort),
    # entropy, and top-k on device before transferring tiny summaries to CPU.
    logits_f32 = logits[0, :-1, :].float()           # (seq_len-1, vocab_size)
    probs = torch.softmax(logits_f32, dim=-1)        # (seq_len-1, vocab_size)
    target_ids_dev = input_ids[0, 1:]                # (seq_len-1,)

    actual_probs_t = probs.gather(1, target_ids_dev.unsqueeze(1)).squeeze(1)  # (seq_len-1,)
    ranks_t = (probs > actual_probs_t.unsqueeze(1)).sum(dim=-1)               # (seq_len-1,)
    entropies_t = -(probs * torch.log2(probs.clamp_min(1e-12))).sum(dim=-1)   # (seq_len-1,)
    topk_probs_all, topk_ids_all = torch.topk(probs, k=top_k, dim=-1)         # (seq_len-1, top_k)

    target_ids_list = target_ids_dev.cpu().tolist()
    actual_probs_list = actual_probs_t.cpu().tolist()
    ranks_list = ranks_t.cpu().tolist()
    entropies_list = entropies_t.cpu().tolist()
    topk_probs_list = topk_probs_all.cpu().tolist()
    topk_ids_list = topk_ids_all.cpu().tolist()

    # Per-position TokenAnalysis assembly
    token_analyses = []
    top1_probs_list = actual_probs_list

    for t in range(seq_len - 1):
        target_id = target_ids_list[t]
        ta = TokenAnalysis(
            position=t,
            token_id=target_id,
            token_str=tokenizer.decode([target_id]),
            top1_prob=actual_probs_list[t],
            top1_rank=ranks_list[t],
            entropy=entropies_list[t],
            top5_tokens=[tokenizer.decode([tid]) for tid in topk_ids_list[t]],
            top5_probs=topk_probs_list[t],
            top5_ids=topk_ids_list[t],
        )
        token_analyses.append(ta)

    # Summary statistics
    probs_arr = np.array(top1_probs_list)
    ent_arr = np.array(entropies_list)
    min_idx = int(np.argmin(probs_arr))

    return ConfidenceRecord(
        text=text,
        category=category,
        label=label,
        mode="fixed",
        num_tokens=seq_len,
        tokens=token_analyses,
        mean_top1_prob=float(probs_arr.mean()),
        mean_entropy=float(ent_arr.mean()),
        std_top1_prob=float(probs_arr.std()),
        std_entropy=float(ent_arr.std()),
        min_confidence_pos=min_idx,
        min_confidence_token=token_analyses[min_idx].token_str,
        min_confidence_value=float(probs_arr[min_idx]),
        model_name=model_name,
        model_revision=revision,
    )


# ---------------------------------------------------------------------------
# Generation-based analysis
# ---------------------------------------------------------------------------

@torch.no_grad()
def analyze_generation(
    prompt: str,
    max_new_tokens: int = 50,
    category: str = "",
    label: str = "",
    model_name: str = "EleutherAI/pythia-160m",
    revision: str = "main",
    top_k: int = 5,
    temperature: float = 1.0,
    do_sample: bool = False,
) -> ConfidenceRecord:
    """
    Generate text from a prompt and capture confidence at each generated token.

    Uses model.generate() with output_scores=True to get the logits at each
    generation step. Then analyzes the model's confidence in its own choices.
    """
    model, tokenizer, device = load_model(model_name, revision)

    inputs = tokenizer(prompt, return_tensors="pt").to(device)
    prompt_len = inputs["input_ids"].shape[1]

    gen_output = model.generate(
        **inputs,
        max_new_tokens=max_new_tokens,
        temperature=temperature,
        do_sample=do_sample,
        output_scores=True,
        return_dict_in_generate=True,
    )

    # gen_output.sequences: (1, prompt_len + generated_len)
    # gen_output.scores: tuple of (1, vocab_size) tensors, one per generated token
    generated_ids = gen_output.sequences[0, prompt_len:]
    scores = gen_output.scores

    full_text = tokenizer.decode(gen_output.sequences[0])

    token_analyses = []
    top1_probs_list = []
    entropies_list = []

    if scores:
        scores_stack = torch.stack([s[0].float() for s in scores], dim=0)     # (T, vocab)
        probs_all = torch.softmax(scores_stack, dim=-1)                       # (T, vocab)
        chosen_ids_dev = generated_ids[:len(scores)].to(probs_all.device)     # (T,)
        actual_probs_t = probs_all.gather(1, chosen_ids_dev.unsqueeze(1)).squeeze(1)
        ranks_t = (probs_all > actual_probs_t.unsqueeze(1)).sum(dim=-1)
        entropies_t = -(probs_all * torch.log2(probs_all.clamp_min(1e-12))).sum(dim=-1)
        topk_probs_all, topk_ids_all = torch.topk(probs_all, k=top_k, dim=-1)

        chosen_list = chosen_ids_dev.cpu().tolist()
        top1_probs_list = actual_probs_t.cpu().tolist()
        ranks_list = ranks_t.cpu().tolist()
        entropies_list = entropies_t.cpu().tolist()
        topk_probs_list = topk_probs_all.cpu().tolist()
        topk_ids_list = topk_ids_all.cpu().tolist()

        for t, chosen_id in enumerate(chosen_list):
            ta = TokenAnalysis(
                position=prompt_len + t,
                token_id=chosen_id,
                token_str=tokenizer.decode([chosen_id]),
                top1_prob=top1_probs_list[t],
                top1_rank=ranks_list[t],
                entropy=entropies_list[t],
                top5_tokens=[tokenizer.decode([tid]) for tid in topk_ids_list[t]],
                top5_probs=topk_probs_list[t],
                top5_ids=topk_ids_list[t],
            )
            token_analyses.append(ta)

    probs_arr = np.array(top1_probs_list) if top1_probs_list else np.array([0.0])
    ent_arr = np.array(entropies_list) if entropies_list else np.array([0.0])
    min_idx = int(np.argmin(probs_arr))

    return ConfidenceRecord(
        text=full_text,
        category=category,
        label=label,
        mode="generated",
        num_tokens=len(gen_output.sequences[0]),
        tokens=token_analyses,
        mean_top1_prob=float(probs_arr.mean()),
        mean_entropy=float(ent_arr.mean()),
        std_top1_prob=float(probs_arr.std()),
        std_entropy=float(ent_arr.std()),
        min_confidence_pos=min_idx,
        min_confidence_token=token_analyses[min_idx].token_str if token_analyses else "",
        min_confidence_value=float(probs_arr[min_idx]),
        model_name=model_name,
        model_revision=revision,
        metadata={"prompt": prompt, "max_new_tokens": max_new_tokens},
    )
