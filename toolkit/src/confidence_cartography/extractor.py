"""Confidence extraction engine with HuggingFace and Ollama backends.

Adapted from confidence-cartography/src/engine.py.
Key change: class-based design (no global singletons) so both backends
can coexist in the same process.
"""

from __future__ import annotations

import gc
import math
from abc import ABC, abstractmethod
from typing import Optional

import numpy as np

from .schema import TokenAnalysis, ConfidenceRecord


# ---------------------------------------------------------------------------
# Device selection helper
# ---------------------------------------------------------------------------

def get_device():
    """Pick the best available device: MPS > CUDA > CPU."""
    import torch
    if torch.backends.mps.is_available():
        return torch.device("mps")
    if torch.cuda.is_available():
        return torch.device("cuda")
    return torch.device("cpu")


def truncate_token(token_str: str, max_len: int = 12) -> str:
    """Truncate a token string for display in plots."""
    if len(token_str) > max_len:
        return token_str[:max_len - 1] + "~"
    return token_str


# ---------------------------------------------------------------------------
# Abstract base
# ---------------------------------------------------------------------------

class ConfidenceExtractor(ABC):
    """Abstract base for confidence extraction backends."""

    @abstractmethod
    def analyze_text(
        self,
        text: str,
        category: str = "",
        label: str = "",
    ) -> ConfidenceRecord:
        """Teacher-forced confidence analysis of fixed text."""
        ...

    @abstractmethod
    def get_backend_name(self) -> str:
        ...

    def compare_versions(self, text_a: str, text_b: str) -> dict:
        """Compare confidence between two text versions.

        Returns dict with records and the confidence ratio.
        """
        rec_a = self.analyze_text(text_a, label="version_a")
        rec_b = self.analyze_text(text_b, label="version_b")
        ratio = (
            rec_a.mean_top1_prob / rec_b.mean_top1_prob
            if rec_b.mean_top1_prob > 0
            else float("inf")
        )
        return {
            "record_a": rec_a,
            "record_b": rec_b,
            "confidence_ratio": ratio,
        }


# ---------------------------------------------------------------------------
# HuggingFace backend — full-fidelity teacher-forced analysis
# ---------------------------------------------------------------------------

class HuggingFaceExtractor(ConfidenceExtractor):
    """Full-fidelity confidence extraction using HuggingFace transformers.

    Loads a causal LM and performs teacher-forced analysis: feed the entire
    text through in one forward pass, measure P(actual token) at each position.
    """

    def __init__(
        self,
        model_name: str = "EleutherAI/pythia-160m",
        revision: str = "main",
        dtype: Optional[str] = None,
    ):
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer

        self.model_name = model_name
        self.revision = revision
        self.device = get_device()

        use_dtype = torch.float16 if dtype == "float16" else torch.float32
        print(f"Loading {model_name} (revision={revision}, dtype={use_dtype}) on {self.device}...")

        self.tokenizer = AutoTokenizer.from_pretrained(model_name, revision=revision)
        if self.tokenizer.pad_token is None:
            self.tokenizer.pad_token = self.tokenizer.eos_token

        try:
            self.model = AutoModelForCausalLM.from_pretrained(
                model_name, revision=revision, dtype=use_dtype,
            ).to(self.device)
        except OSError:
            self.model = AutoModelForCausalLM.from_pretrained(
                model_name, revision=revision, dtype=use_dtype,
                use_safetensors=False,
            ).to(self.device)

        self.model.eval()
        print(f"  Loaded. Vocab={self.tokenizer.vocab_size}, Device={self.device}")

    def get_backend_name(self) -> str:
        return "huggingface"

    def unload(self):
        """Free model memory."""
        import torch
        del self.model
        del self.tokenizer
        self.model = None
        self.tokenizer = None
        gc.collect()
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
        if hasattr(torch, "mps") and hasattr(torch.mps, "empty_cache"):
            torch.mps.empty_cache()

    def analyze_text(
        self,
        text: str,
        category: str = "",
        label: str = "",
        top_k: int = 5,
    ) -> ConfidenceRecord:
        """Teacher-forced confidence analysis of fixed text.

        Feed the entire text through the model in one forward pass.
        At each position t, the model outputs a distribution over the next token.
        We measure how much probability it assigns to the ACTUAL token at t+1.
        """
        import torch

        with torch.no_grad():
            inputs = self.tokenizer(text, return_tensors="pt").to(self.device)
            input_ids = inputs["input_ids"]
            seq_len = input_ids.shape[1]

            if seq_len < 2:
                raise ValueError(f"Text too short ({seq_len} tokens): '{text}'")

            outputs = self.model(**inputs)
            logits = outputs.logits  # (1, seq_len, vocab_size)

            # Move to CPU for analysis
            logits_cpu = logits[0, :-1, :].cpu().float()
            probs = torch.softmax(logits_cpu, dim=-1)
            target_ids = input_ids[0, 1:].cpu()

            token_analyses = []
            top1_probs_list = []
            entropies_list = []

            for t in range(seq_len - 1):
                target_id = target_ids[t].item()
                target_str = self.tokenizer.decode([target_id])
                prob_dist = probs[t]

                actual_prob = prob_dist[target_id].item()

                sorted_indices = torch.argsort(prob_dist, descending=True)
                rank = (sorted_indices == target_id).nonzero(as_tuple=True)[0].item()

                entropy = -(prob_dist * torch.log2(prob_dist + 1e-12)).sum().item()

                topk_probs_t, topk_ids_t = torch.topk(prob_dist, k=top_k)
                topk_strs = [self.tokenizer.decode([tid]) for tid in topk_ids_t.tolist()]

                ta = TokenAnalysis(
                    position=t,
                    token_id=target_id,
                    token_str=target_str,
                    top1_prob=actual_prob,
                    top1_rank=rank,
                    entropy=entropy,
                    top5_tokens=topk_strs,
                    top5_probs=topk_probs_t.tolist(),
                    top5_ids=topk_ids_t.tolist(),
                )
                token_analyses.append(ta)
                top1_probs_list.append(actual_prob)
                entropies_list.append(entropy)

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
                model_name=self.model_name,
                model_revision=self.revision,
                backend="huggingface",
                approximate=False,
            )


# ---------------------------------------------------------------------------
# Ollama backend — approximate confidence via generation logprobs
# ---------------------------------------------------------------------------

class OllamaExtractor(ConfidenceExtractor):
    """Approximate confidence extraction using Ollama's generation logprobs.

    Ollama does not support teacher-forced prompt logprobs. This backend
    uses generation-based analysis: ask the model to generate text and
    capture the logprobs of its own generated tokens.

    For scoring arbitrary text (not model-generated), we use a
    "repeat after me" prompt as an approximation.

    Records are marked approximate=True.
    """

    def __init__(
        self,
        base_url: str = "http://localhost:11434",
        model: str = "llama3.1:8b",
        top_logprobs: int = 20,
        timeout: int = 120,
    ):
        import httpx
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.top_logprobs = top_logprobs
        self.client = httpx.Client(base_url=self.base_url, timeout=timeout)

    def get_backend_name(self) -> str:
        return "ollama"

    def analyze_text(
        self,
        text: str,
        category: str = "",
        label: str = "",
    ) -> ConfidenceRecord:
        """Approximate teacher-forced analysis via Ollama.

        Strategy: provide the text as a "repeat" prompt and capture logprobs
        on the model's generated continuation. This approximates the model's
        familiarity with the content.
        """
        # Ask the model to reproduce the text verbatim
        prompt = (
            "Repeat the following text exactly, word for word, "
            "with no additions or changes:\n\n"
            f"{text}"
        )

        response = self.client.post("/api/generate", json={
            "model": self.model,
            "prompt": prompt,
            "raw": True,
            "options": {
                "num_predict": max(len(text.split()) * 3, 50),
                "temperature": 0.0,
            },
            "stream": False,
        })
        response.raise_for_status()
        data = response.json()

        # Parse the response — Ollama returns logprobs when available
        # As of Ollama 0.5+, logprobs are in the response
        generated_text = data.get("response", "")
        prompt_eval_count = data.get("prompt_eval_count", 0)
        eval_count = data.get("eval_count", 0)

        # Build TokenAnalysis list from whatever logprobs are available
        token_analyses = []
        top1_probs_list = []
        entropies_list = []

        # Check for detailed token-level logprobs
        # Ollama may return these in different formats depending on version
        logprobs_data = data.get("logprobs", None)

        if logprobs_data and isinstance(logprobs_data, list):
            for i, lp in enumerate(logprobs_data):
                token_str = lp.get("token", "")
                logprob = lp.get("logprob", -10.0)
                prob = math.exp(logprob)

                top_logprobs_list = lp.get("top_logprobs", [])
                top5_tokens = []
                top5_probs = []
                top5_ids = []
                for j, tlp in enumerate(top_logprobs_list[:5]):
                    top5_tokens.append(tlp.get("token", ""))
                    top5_probs.append(math.exp(tlp.get("logprob", -10.0)))
                    top5_ids.append(tlp.get("id", 0))

                # Approximate entropy from top logprobs
                if top_logprobs_list:
                    probs_for_entropy = [math.exp(t.get("logprob", -10.0)) for t in top_logprobs_list]
                    total = sum(probs_for_entropy)
                    if total > 0:
                        normed = [p / total for p in probs_for_entropy]
                        entropy = -sum(p * math.log2(p + 1e-12) for p in normed)
                    else:
                        entropy = 0.0
                else:
                    entropy = 0.0

                ta = TokenAnalysis(
                    position=i,
                    token_id=top5_ids[0] if top5_ids else 0,
                    token_str=token_str,
                    top1_prob=prob,
                    top1_rank=0,
                    entropy=entropy,
                    top5_tokens=top5_tokens or [token_str],
                    top5_probs=top5_probs or [prob],
                    top5_ids=top5_ids or [0],
                )
                token_analyses.append(ta)
                top1_probs_list.append(prob)
                entropies_list.append(entropy)

        # If no detailed logprobs, create a single-point summary
        if not token_analyses:
            # Fallback: estimate confidence from the overall response
            # Use a heuristic based on eval_count
            ta = TokenAnalysis(
                position=0,
                token_id=0,
                token_str=generated_text[:20] if generated_text else "",
                top1_prob=0.5,  # Unknown — use neutral
                top1_rank=0,
                entropy=5.0,    # Unknown — use moderate
                top5_tokens=[generated_text[:20] if generated_text else ""],
                top5_probs=[0.5],
                top5_ids=[0],
            )
            token_analyses.append(ta)
            top1_probs_list.append(0.5)
            entropies_list.append(5.0)

        probs_arr = np.array(top1_probs_list)
        ent_arr = np.array(entropies_list)
        min_idx = int(np.argmin(probs_arr))

        return ConfidenceRecord(
            text=text,
            category=category,
            label=label,
            mode="generated",
            num_tokens=eval_count or len(token_analyses),
            tokens=token_analyses,
            mean_top1_prob=float(probs_arr.mean()),
            mean_entropy=float(ent_arr.mean()),
            std_top1_prob=float(probs_arr.std()),
            std_entropy=float(ent_arr.std()),
            min_confidence_pos=min_idx,
            min_confidence_token=token_analyses[min_idx].token_str,
            min_confidence_value=float(probs_arr[min_idx]),
            model_name=self.model,
            model_revision="ollama",
            backend="ollama",
            approximate=True,
            metadata={
                "prompt_eval_count": prompt_eval_count,
                "eval_count": eval_count,
                "generated_text": generated_text[:500],
            },
        )

    def analyze_generation(
        self,
        prompt: str,
        max_new_tokens: int = 200,
        category: str = "",
        label: str = "",
        temperature: float = 0.7,
    ) -> ConfidenceRecord:
        """Generate a response and capture confidence of generated tokens.

        This is the natural use case for Ollama — score the model's own output.
        """
        response = self.client.post("/api/generate", json={
            "model": self.model,
            "prompt": prompt,
            "options": {
                "num_predict": max_new_tokens,
                "temperature": temperature,
            },
            "stream": False,
        })
        response.raise_for_status()
        data = response.json()

        generated_text = data.get("response", "")
        eval_count = data.get("eval_count", 0)

        # Same logprob parsing as analyze_text
        token_analyses = []
        top1_probs_list = []
        entropies_list = []

        logprobs_data = data.get("logprobs", None)
        if logprobs_data and isinstance(logprobs_data, list):
            for i, lp in enumerate(logprobs_data):
                token_str = lp.get("token", "")
                logprob = lp.get("logprob", -10.0)
                prob = math.exp(logprob)

                top_logprobs_list = lp.get("top_logprobs", [])
                top5_tokens = [t.get("token", "") for t in top_logprobs_list[:5]]
                top5_probs = [math.exp(t.get("logprob", -10.0)) for t in top_logprobs_list[:5]]
                top5_ids = [t.get("id", 0) for t in top_logprobs_list[:5]]

                if top_logprobs_list:
                    probs_for_entropy = [math.exp(t.get("logprob", -10.0)) for t in top_logprobs_list]
                    total = sum(probs_for_entropy)
                    normed = [p / total for p in probs_for_entropy] if total > 0 else probs_for_entropy
                    entropy = -sum(p * math.log2(p + 1e-12) for p in normed)
                else:
                    entropy = 0.0

                ta = TokenAnalysis(
                    position=i, token_id=top5_ids[0] if top5_ids else 0,
                    token_str=token_str, top1_prob=prob, top1_rank=0,
                    entropy=entropy,
                    top5_tokens=top5_tokens or [token_str],
                    top5_probs=top5_probs or [prob],
                    top5_ids=top5_ids or [0],
                )
                token_analyses.append(ta)
                top1_probs_list.append(prob)
                entropies_list.append(entropy)

        if not token_analyses:
            ta = TokenAnalysis(
                position=0, token_id=0,
                token_str=generated_text[:20] if generated_text else "",
                top1_prob=0.5, top1_rank=0, entropy=5.0,
                top5_tokens=[""], top5_probs=[0.5], top5_ids=[0],
            )
            token_analyses.append(ta)
            top1_probs_list.append(0.5)
            entropies_list.append(5.0)

        probs_arr = np.array(top1_probs_list)
        ent_arr = np.array(entropies_list)
        min_idx = int(np.argmin(probs_arr))

        return ConfidenceRecord(
            text=generated_text,
            category=category,
            label=label,
            mode="generated",
            num_tokens=eval_count or len(token_analyses),
            tokens=token_analyses,
            mean_top1_prob=float(probs_arr.mean()),
            mean_entropy=float(ent_arr.mean()),
            std_top1_prob=float(probs_arr.std()),
            std_entropy=float(ent_arr.std()),
            min_confidence_pos=min_idx,
            min_confidence_token=token_analyses[min_idx].token_str,
            min_confidence_value=float(probs_arr[min_idx]),
            model_name=self.model,
            model_revision="ollama",
            backend="ollama",
            approximate=True,
            metadata={
                "prompt": prompt[:500],
                "eval_count": eval_count,
            },
        )


# ---------------------------------------------------------------------------
# Factory
# ---------------------------------------------------------------------------

def create_extractor(config: dict) -> ConfidenceExtractor:
    """Create an extractor from a config dict (loaded from config.yaml).

    Usage:
        import yaml
        with open("config.yaml") as f:
            cfg = yaml.safe_load(f)
        extractor = create_extractor(cfg)
    """
    backend = config.get("backend", "huggingface")

    if backend == "huggingface":
        hf_cfg = config.get("huggingface", {})
        return HuggingFaceExtractor(
            model_name=hf_cfg.get("model_name", "EleutherAI/pythia-160m"),
            revision=hf_cfg.get("revision", "main"),
            dtype=hf_cfg.get("dtype", None),
        )
    elif backend == "ollama":
        ol_cfg = config.get("ollama", {})
        return OllamaExtractor(
            base_url=ol_cfg.get("base_url", "http://localhost:11434"),
            model=ol_cfg.get("model", "llama3.1:8b"),
            top_logprobs=ol_cfg.get("top_logprobs", 20),
            timeout=ol_cfg.get("timeout", 120),
        )
    else:
        raise ValueError(f"Unknown backend: {backend!r}. Use 'huggingface' or 'ollama'.")
