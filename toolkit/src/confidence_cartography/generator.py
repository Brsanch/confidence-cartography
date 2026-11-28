"""Generative RAG with confidence overlay.

Two modes:

1. **HuggingFace (self-scoring)**: Load a single model (e.g. Qwen2.5-32B) via
   transformers. It generates the answer, then we run teacher-forced confidence
   scoring on its own output using the same model weights. This is the
   theoretically correct approach — the confidence map tells you how confident
   the *author* of the text was about each token.

2. **Ollama (separate scoring)**: Generate via Ollama API, score with whatever
   HuggingFace extractor is configured. This is faster to set up but the
   confidence scores come from a different model than the one that wrote the
   text, which is less meaningful.

The HuggingFace mode is preferred. Use Ollama mode only if the generation
model is too large to load via transformers on your hardware.
"""

from __future__ import annotations

import gc
import re
import time
from dataclasses import dataclass
from typing import Optional

import numpy as np

from .extractor import ConfidenceExtractor, HuggingFaceExtractor
from .flags import flag_transmissibility
from .schema import TokenAnalysis, ConfidenceRecord


# ---------------------------------------------------------------------------
# Data structures
# ---------------------------------------------------------------------------

@dataclass
class ScoredSentence:
    """A single sentence from the generated answer, with confidence metadata."""
    sentence: str
    mean_confidence: float
    min_confidence: float = 0.0
    max_confidence: float = 1.0
    flag: Optional[str] = None
    token_count: int = 0


@dataclass
class GenerativeResult:
    """Full result from generative RAG with confidence overlay."""
    query: str
    generated_answer: str
    scored_sentences: list[ScoredSentence]
    overall_confidence: float
    source_chunks: list[dict]
    generation_model: str
    scoring_model: str
    generation_time_s: float = 0.0
    scoring_time_s: float = 0.0
    html: str = ""


# ---------------------------------------------------------------------------
# Sentence splitting
# ---------------------------------------------------------------------------

def split_into_sentences(text: str) -> list[str]:
    """Split text into sentences. Handles abbreviations and decimals."""
    sentences = re.split(r'(?<=[.!?])\s+', text.strip())
    merged = []
    for s in sentences:
        s = s.strip()
        if not s:
            continue
        if merged and len(s.split()) < 3:
            merged[-1] = merged[-1] + " " + s
        else:
            merged.append(s)
    return merged


# ---------------------------------------------------------------------------
# Shared prompt builder
# ---------------------------------------------------------------------------

def build_rag_prompt(query: str, context_chunks: list[dict]) -> str:
    """Build a RAG prompt from the query and retrieved chunks."""
    context_block = ""
    for i, chunk in enumerate(context_chunks, 1):
        source = chunk.get("source_file", "unknown")
        page = chunk.get("page")
        header = f"[Source {i}: {source}"
        if page is not None:
            header += f", p.{page}"
        header += "]"
        context_block += f"{header}\n{chunk['text']}\n\n"

    return (
        "You are a precise, factual research assistant. "
        "Answer the question using ONLY the provided context. "
        "If the context doesn't contain enough information, say so clearly. "
        "Be concise and specific. Cite which source number(s) support each claim.\n\n"
        f"--- CONTEXT ---\n{context_block}"
        f"--- QUESTION ---\n{query}\n\n"
        "--- ANSWER ---\n"
    )


# ---------------------------------------------------------------------------
# HuggingFace generative RAG (self-scoring — the correct approach)
# ---------------------------------------------------------------------------

class HFGenerativeRAG:
    """Generate + self-score using a single HuggingFace model.

    The same model that writes the answer also provides the confidence map.
    This is the theoretically correct setup: the confidence scores tell you
    how probable each token was according to the model that chose it.

    Args:
        model_name: HuggingFace model ID (e.g. "Qwen/Qwen2.5-7B-Instruct").
        dtype: "float16" or "float32".
        max_new_tokens: Max generation length.
    """

    def __init__(
        self,
        model_name: str = "Qwen/Qwen2.5-7B-Instruct",
        dtype: str = "float16",
        max_new_tokens: int = 512,
    ):
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer

        self.model_name = model_name
        self.max_new_tokens = max_new_tokens

        # Device selection
        if torch.backends.mps.is_available():
            self.device = torch.device("mps")
        elif torch.cuda.is_available():
            self.device = torch.device("cuda")
        else:
            self.device = torch.device("cpu")

        use_dtype = torch.float16 if dtype == "float16" else torch.float32

        print(f"Loading generation model {model_name} ({use_dtype}) on {self.device}...")
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        if self.tokenizer.pad_token is None:
            self.tokenizer.pad_token = self.tokenizer.eos_token

        self.model = AutoModelForCausalLM.from_pretrained(
            model_name, dtype=use_dtype,
        ).to(self.device)
        self.model.eval()
        print(f"  Loaded. {sum(p.numel() for p in self.model.parameters()) / 1e9:.1f}B params")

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

    def generate_answer(self, prompt: str) -> tuple[str, list[int], int, float]:
        """Generate an answer and return (text, full_token_ids, prompt_length, time).

        We keep the full token IDs so we can do teacher-forced scoring on them
        without re-tokenizing.
        """
        import torch

        t0 = time.time()

        inputs = self.tokenizer(prompt, return_tensors="pt").to(self.device)
        prompt_len = inputs["input_ids"].shape[1]

        with torch.no_grad():
            output_ids = self.model.generate(
                **inputs,
                max_new_tokens=self.max_new_tokens,
                do_sample=True,
                temperature=0.3,
                top_p=0.9,
            )

        full_ids = output_ids[0].cpu().tolist()
        answer_text = self.tokenizer.decode(
            full_ids[prompt_len:], skip_special_tokens=True
        ).strip()

        elapsed = time.time() - t0
        return answer_text, full_ids, prompt_len, elapsed

    def score_full_sequence(self, token_ids: list[int], prompt_len: int) -> ConfidenceRecord:
        """Teacher-forced scoring of the generated portion of a sequence.

        Runs the full sequence through the model in one forward pass.
        Returns a ConfidenceRecord covering only the generated tokens
        (positions >= prompt_len).
        """
        import torch

        with torch.no_grad():
            input_tensor = torch.tensor([token_ids], device=self.device)
            outputs = self.model(input_ids=input_tensor)

            # logits shape: (1, seq_len, vocab_size)
            # We want positions prompt_len-1 through end-1 (predicting prompt_len through end)
            logits_cpu = outputs.logits[0, prompt_len - 1:-1, :].cpu().float()
            probs = torch.softmax(logits_cpu, dim=-1)
            target_ids = token_ids[prompt_len:]

            token_analyses = []
            top1_probs = []
            entropies = []

            for t in range(len(target_ids)):
                target_id = target_ids[t]
                target_str = self.tokenizer.decode([target_id])
                prob_dist = probs[t]

                actual_prob = prob_dist[target_id].item()
                sorted_indices = torch.argsort(prob_dist, descending=True)
                rank = (sorted_indices == target_id).nonzero(as_tuple=True)[0].item()
                entropy = -(prob_dist * torch.log2(prob_dist + 1e-12)).sum().item()

                topk_probs_t, topk_ids_t = torch.topk(prob_dist, k=5)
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
                top1_probs.append(actual_prob)
                entropies.append(entropy)

        probs_arr = np.array(top1_probs)
        ent_arr = np.array(entropies)
        min_idx = int(np.argmin(probs_arr)) if len(probs_arr) > 0 else 0

        generated_text = self.tokenizer.decode(target_ids, skip_special_tokens=True)

        return ConfidenceRecord(
            text=generated_text,
            category="generation",
            label="self_scored",
            mode="generated",
            num_tokens=len(target_ids),
            tokens=token_analyses,
            mean_top1_prob=float(probs_arr.mean()) if len(probs_arr) > 0 else 0.0,
            mean_entropy=float(ent_arr.mean()) if len(ent_arr) > 0 else 0.0,
            std_top1_prob=float(probs_arr.std()) if len(probs_arr) > 0 else 0.0,
            std_entropy=float(ent_arr.std()) if len(ent_arr) > 0 else 0.0,
            min_confidence_pos=min_idx,
            min_confidence_token=token_analyses[min_idx].token_str if token_analyses else "",
            min_confidence_value=float(probs_arr[min_idx]) if len(probs_arr) > 0 else 0.0,
            model_name=self.model_name,
            model_revision="main",
            backend="huggingface",
            approximate=False,
        )

    def score_sentence(self, sentence: str) -> ConfidenceRecord:
        """Score an individual sentence (standalone, not from generation context).

        Used for per-sentence scoring of the generated answer.
        """
        import torch

        with torch.no_grad():
            inputs = self.tokenizer(sentence, return_tensors="pt").to(self.device)
            input_ids = inputs["input_ids"]
            seq_len = input_ids.shape[1]

            if seq_len < 2:
                raise ValueError(f"Sentence too short ({seq_len} tokens)")

            outputs = self.model(**inputs)
            logits_cpu = outputs.logits[0, :-1, :].cpu().float()
            probs = torch.softmax(logits_cpu, dim=-1)
            target_ids = input_ids[0, 1:].cpu()

            token_analyses = []
            top1_probs = []
            entropies = []

            for t in range(seq_len - 1):
                target_id = target_ids[t].item()
                target_str = self.tokenizer.decode([target_id])
                prob_dist = probs[t]

                actual_prob = prob_dist[target_id].item()
                sorted_indices = torch.argsort(prob_dist, descending=True)
                rank = (sorted_indices == target_id).nonzero(as_tuple=True)[0].item()
                entropy = -(prob_dist * torch.log2(prob_dist + 1e-12)).sum().item()

                topk_probs_t, topk_ids_t = torch.topk(prob_dist, k=5)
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
                top1_probs.append(actual_prob)
                entropies.append(entropy)

        probs_arr = np.array(top1_probs)
        ent_arr = np.array(entropies)
        min_idx = int(np.argmin(probs_arr)) if len(probs_arr) > 0 else 0

        return ConfidenceRecord(
            text=sentence,
            category="sentence",
            label="self_scored",
            mode="fixed",
            num_tokens=seq_len,
            tokens=token_analyses,
            mean_top1_prob=float(probs_arr.mean()),
            mean_entropy=float(ent_arr.mean()),
            std_top1_prob=float(probs_arr.std()),
            std_entropy=float(ent_arr.std()),
            min_confidence_pos=min_idx,
            min_confidence_token=token_analyses[min_idx].token_str if token_analyses else "",
            min_confidence_value=float(probs_arr[min_idx]) if len(probs_arr) > 0 else 0.0,
            model_name=self.model_name,
            model_revision="main",
            backend="huggingface",
            approximate=False,
        )


# ---------------------------------------------------------------------------
# Ollama generative RAG (separate scoring — legacy/fallback)
# ---------------------------------------------------------------------------

class OllamaGenerativeRAG:
    """Generate via Ollama, score with a separate HuggingFace extractor.

    The confidence scores come from a different model than the generator,
    so they measure "how predictable is this text to the scorer?" rather
    than "how confident was the author?"

    Use this only if the generation model doesn't fit in RAM via transformers.
    """

    def __init__(
        self,
        extractor: ConfidenceExtractor,
        ollama_base_url: str = "http://localhost:11434",
        generation_model: str = "qwen2.5:32b-instruct-q6_K",
        timeout: int = 300,
    ):
        import httpx

        self.extractor = extractor
        self.generation_model = generation_model
        self.client = httpx.Client(
            base_url=ollama_base_url.rstrip("/"),
            timeout=timeout,
        )

    def generate_answer(self, prompt: str) -> tuple[str, float]:
        """Call Ollama to generate."""
        t0 = time.time()
        resp = self.client.post("/api/generate", json={
            "model": self.generation_model,
            "prompt": prompt,
            "options": {
                "temperature": 0.3,
                "num_predict": 512,
                "top_p": 0.9,
            },
            "stream": False,
        })
        resp.raise_for_status()
        elapsed = time.time() - t0
        return resp.json().get("response", "").strip(), elapsed


# ---------------------------------------------------------------------------
# Unified GenerativeRAG interface
# ---------------------------------------------------------------------------

class GenerativeRAG:
    """Unified generative RAG that works with either backend.

    backend="huggingface": Loads the generation model via transformers.
        Same model generates AND scores (self-scoring). Theoretically correct.

    backend="ollama": Generates via Ollama API, scores with the configured
        HuggingFace extractor. Faster setup, less meaningful scores.
    """

    def __init__(
        self,
        backend: str = "huggingface",
        # HF backend args
        hf_model_name: str = "Qwen/Qwen2.5-7B-Instruct",
        hf_dtype: str = "float16",
        hf_max_new_tokens: int = 512,
        # Ollama backend args
        extractor: Optional[ConfidenceExtractor] = None,
        ollama_base_url: str = "http://localhost:11434",
        ollama_model: str = "qwen2.5:32b-instruct-q6_K",
        ollama_timeout: int = 300,
    ):
        self.backend = backend

        if backend == "huggingface":
            self._hf = HFGenerativeRAG(
                model_name=hf_model_name,
                dtype=hf_dtype,
                max_new_tokens=hf_max_new_tokens,
            )
            self._ollama = None
            self.generation_model = hf_model_name
            self.scoring_model = hf_model_name  # same model!
        elif backend == "ollama":
            if extractor is None:
                raise ValueError("Ollama backend requires an extractor for scoring")
            self._hf = None
            self._ollama = OllamaGenerativeRAG(
                extractor=extractor,
                ollama_base_url=ollama_base_url,
                generation_model=ollama_model,
                timeout=ollama_timeout,
            )
            self.generation_model = ollama_model
            self.scoring_model = getattr(extractor, 'model_name', 'unknown')
        else:
            raise ValueError(f"Unknown backend: {backend!r}")

    def unload(self):
        """Free model memory (HF backend only)."""
        if self._hf is not None:
            self._hf.unload()

    def score_answer(self, answer: str) -> tuple[list[ScoredSentence], float]:
        """Score each sentence of the generated answer."""
        t0 = time.time()
        sentences = split_into_sentences(answer)
        scored = []

        for sent in sentences:
            if len(sent.split()) < 3:
                scored.append(ScoredSentence(
                    sentence=sent, mean_confidence=0.5,
                    flag=None, token_count=len(sent.split()),
                ))
                continue

            try:
                sent_for_analysis = sent[:800] if len(sent) > 800 else sent

                if self._hf is not None:
                    record = self._hf.score_sentence(sent_for_analysis)
                else:
                    record = self._ollama.extractor.analyze_text(sent_for_analysis)

                flags = flag_transmissibility(record)
                probs = [t.top1_prob for t in record.tokens] if record.tokens else [record.mean_top1_prob]

                scored.append(ScoredSentence(
                    sentence=sent,
                    mean_confidence=record.mean_top1_prob,
                    min_confidence=min(probs),
                    max_confidence=max(probs),
                    flag=flags[0] if flags else None,
                    token_count=record.num_tokens,
                ))
            except Exception as e:
                scored.append(ScoredSentence(
                    sentence=sent, mean_confidence=0.5,
                    flag=f"scoring_error: {str(e)[:50]}",
                    token_count=len(sent.split()),
                ))

        elapsed = time.time() - t0
        return scored, elapsed

    def generate_html(self, scored_sentences: list[ScoredSentence]) -> str:
        """Render scored sentences as color-coded HTML."""
        parts = []
        for ss in scored_sentences:
            conf = ss.mean_confidence
            if conf >= 0.6:
                r, g, b = 76, 175, 80
                alpha = 0.15 + 0.35 * ((conf - 0.6) / 0.4)
            elif conf >= 0.3:
                r, g, b = 255, 193, 7
                alpha = 0.15 + 0.35 * ((conf - 0.3) / 0.3)
            else:
                r, g, b = 244, 67, 54
                alpha = 0.2 + 0.4 * ((0.3 - conf) / 0.3)

            style = (
                f"background:rgba({r},{g},{b},{alpha:.2f});"
                f"padding:2px 4px;border-radius:3px;margin:1px;"
                f"display:inline"
            )

            flag_html = ""
            if ss.flag:
                flag_html = (
                    f" <span style='color:#d32f2f;font-size:0.8em;'>"
                    f"[{ss.flag}]</span>"
                )

            tooltip = f"Confidence: {conf:.1%}"
            parts.append(
                f"<span style='{style}' title='{tooltip}'>"
                f"{ss.sentence}</span>{flag_html} "
            )

        return (
            "<div style='font-family:Georgia,serif;line-height:2.0;font-size:1.05em;'>"
            + "".join(parts)
            + "</div>"
        )

    def query(
        self,
        query: str,
        retrieved_chunks: list[dict],
    ) -> GenerativeResult:
        """Full pipeline: retrieve context -> generate answer -> score -> render."""
        if not retrieved_chunks:
            return GenerativeResult(
                query=query,
                generated_answer="No relevant documents found in the knowledge base.",
                scored_sentences=[], overall_confidence=0.0,
                source_chunks=[], generation_model=self.generation_model,
                scoring_model=self.scoring_model,
                html="<p>No relevant documents found.</p>",
            )

        prompt = build_rag_prompt(query, retrieved_chunks)

        # Generate
        if self._hf is not None:
            answer, full_ids, prompt_len, gen_time = self._hf.generate_answer(prompt)
        else:
            answer, gen_time = self._ollama.generate_answer(prompt)

        if not answer.strip():
            return GenerativeResult(
                query=query,
                generated_answer="The model returned an empty response.",
                scored_sentences=[], overall_confidence=0.0,
                source_chunks=retrieved_chunks,
                generation_model=self.generation_model,
                scoring_model=self.scoring_model,
                generation_time_s=gen_time,
                html="<p>The model returned an empty response.</p>",
            )

        # Score
        scored, score_time = self.score_answer(answer)

        # Overall confidence (token-weighted)
        total_tokens = sum(s.token_count for s in scored)
        if total_tokens > 0:
            overall = sum(s.mean_confidence * s.token_count for s in scored) / total_tokens
        else:
            overall = sum(s.mean_confidence for s in scored) / len(scored) if scored else 0.0

        html = self.generate_html(scored)

        return GenerativeResult(
            query=query,
            generated_answer=answer,
            scored_sentences=scored,
            overall_confidence=overall,
            source_chunks=retrieved_chunks,
            generation_model=self.generation_model,
            scoring_model=self.scoring_model,
            generation_time_s=gen_time,
            scoring_time_s=score_time,
            html=html,
        )
