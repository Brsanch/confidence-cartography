"""Targeted resampling decoder.

Implements the targeted resampling strategy from the 2026 preprint:
1. Generate a completion.
2. Identify the lowest-confidence token position.
3. Resample K alternatives at that position.
4. Continue generation from each alternative.
5. Return the completion with the highest global confidence.

Status: the claim in version 1.0.0 of the preprint that this strategy matches
best-of-N at 3-5x lower compute is WITHDRAWN (version 1.1 and ../../../CORRECTIONS.md,
CORR-1). In the saved results the practical (blind) variant fixed 1 of 89 items against
5 for best-of-5; only an oracle variant told the error position did better, and the
compute figures were constants, not measurements. This module is kept for reference
only. Preprint. Not peer reviewed.

Adapted from legacy_v1.0.0/src/experiments/exp_targeted_resampling.py.
"""

from __future__ import annotations

from typing import Optional

import numpy as np

from .extractor import ConfidenceExtractor, HuggingFaceExtractor, OllamaExtractor
from .schema import ConfidenceRecord


class TargetedResampler:
    """Targeted resampling at token-level uncertainty points."""

    def __init__(self, extractor: ConfidenceExtractor):
        self.extractor = extractor

    def resample(
        self,
        prompt: str,
        K: int = 5,
        max_new_tokens: int = 100,
    ) -> dict:
        """Generate, find lowest-confidence position, resample K ways, return best.

        Args:
            prompt: The input prompt to complete.
            K: Number of alternative branches to explore.
            max_new_tokens: Maximum tokens to generate per branch.

        Returns:
            dict with keys: text, mean_confidence, resampled, resample_position, etc.
        """
        if isinstance(self.extractor, HuggingFaceExtractor):
            return self._hf_resample(prompt, K, max_new_tokens)
        elif isinstance(self.extractor, OllamaExtractor):
            return self._ollama_resample(prompt, K, max_new_tokens)
        else:
            raise ValueError(f"Unsupported extractor type: {type(self.extractor)}")

    def _hf_resample(self, prompt: str, K: int, max_new_tokens: int) -> dict:
        """Full targeted resampling with HuggingFace backend.

        Uses the model's token-level probabilities to identify the weakest
        point and branch from there.
        """
        import torch

        model = self.extractor.model
        tokenizer = self.extractor.tokenizer
        device = self.extractor.device

        # 1. Generate initial completion (greedy)
        input_ids = tokenizer(prompt, return_tensors="pt")["input_ids"].to(device)
        prompt_len = input_ids.shape[1]

        with torch.no_grad():
            greedy_output = model.generate(
                input_ids=input_ids,
                max_new_tokens=max_new_tokens,
                do_sample=False,
            )

        greedy_ids = greedy_output[0].cpu().tolist()
        greedy_text = tokenizer.decode(greedy_ids[prompt_len:], skip_special_tokens=True)

        # 2. Score the greedy completion to find lowest confidence
        greedy_mean, greedy_per_tok = self._score_sequence(greedy_ids)

        if not greedy_per_tok:
            return {
                "text": greedy_text,
                "mean_confidence": greedy_mean,
                "resampled": False,
                "reason": "no_tokens_to_resample",
            }

        # Only look at generated tokens (not prompt)
        gen_per_tok = greedy_per_tok[prompt_len - 1:]  # offset by 1 for teacher-forced
        if not gen_per_tok:
            return {
                "text": greedy_text,
                "mean_confidence": greedy_mean,
                "resampled": False,
                "reason": "no_generated_tokens",
            }

        # Find lowest confidence in the generated portion
        min_gen_idx = int(np.argmin(gen_per_tok))
        min_pos = prompt_len + min_gen_idx  # absolute position in full sequence

        # 3. Get top-K alternatives at that position
        prefix_ids = greedy_ids[:min_pos]

        with torch.no_grad():
            prefix_tensor = torch.tensor([prefix_ids], device=device)
            outputs = model(input_ids=prefix_tensor)
            logits = outputs.logits[0, -1, :].float()
            probs = torch.softmax(logits, dim=-1)
            topk_probs, topk_ids = torch.topk(probs, K)

        # 4. Branch from each alternative
        branches = []
        for alt_id, alt_prob in zip(topk_ids.cpu().tolist(), topk_probs.cpu().tolist()):
            branched_prefix = prefix_ids + [alt_id]

            with torch.no_grad():
                branch_input = torch.tensor([branched_prefix], device=device)
                remaining = max(max_new_tokens - (min_gen_idx + 1), 10)
                branch_output = model.generate(
                    input_ids=branch_input,
                    max_new_tokens=remaining,
                    do_sample=False,
                )

            branch_ids = branch_output[0].cpu().tolist()
            branch_mean, _ = self._score_sequence(branch_ids)
            branch_text = tokenizer.decode(branch_ids[prompt_len:], skip_special_tokens=True)

            branches.append({
                "text": branch_text,
                "mean_confidence": branch_mean,
                "alt_token": tokenizer.decode([alt_id]),
                "alt_prob": alt_prob,
            })

        # 5. Select best branch
        branches.sort(key=lambda b: b["mean_confidence"], reverse=True)
        best = branches[0]

        return {
            "text": best["text"],
            "mean_confidence": best["mean_confidence"],
            "resampled": True,
            "resample_position": min_pos - prompt_len,
            "original_confidence": greedy_mean,
            "improvement": best["mean_confidence"] - greedy_mean,
            "n_branches": len(branches),
            "original_text": greedy_text,
            "branches_summary": [
                {"token": b["alt_token"], "conf": b["mean_confidence"]}
                for b in branches
            ],
        }

    def _score_sequence(self, token_ids: list[int]) -> tuple[float, list[float]]:
        """Teacher-forced mean confidence for a token sequence.

        Returns (mean_prob, per_token_probs).
        """
        import torch

        model = self.extractor.model
        device = self.extractor.device

        with torch.no_grad():
            input_tensor = torch.tensor([token_ids], device=device)
            outputs = model(input_ids=input_tensor)
            logits = outputs.logits[0, :-1, :].cpu().float()
            probs = torch.softmax(logits, dim=-1)

            target_ids = token_ids[1:]
            per_token_probs = []
            for t in range(len(target_ids)):
                p = probs[t, target_ids[t]].item()
                per_token_probs.append(p)

        mean_prob = float(np.mean(per_token_probs)) if per_token_probs else 0.0
        return mean_prob, per_token_probs

    def _ollama_resample(self, prompt: str, K: int, max_new_tokens: int) -> dict:
        """Approximate resampling with Ollama.

        1. Generate response.
        2. Score it to find weak point (using analyze_text approximation).
        3. Truncate to that point, re-generate K times with temperature.
        4. Score each, return highest confidence.
        """
        client = self.extractor.client
        model = self.extractor.model

        # 1. Generate initial response (greedy)
        resp = client.post("/api/generate", json={
            "model": model,
            "prompt": prompt,
            "options": {"num_predict": max_new_tokens, "temperature": 0.0},
            "stream": False,
        })
        resp.raise_for_status()
        data = resp.json()
        greedy_text = data.get("response", "")

        if not greedy_text.strip():
            return {
                "text": "",
                "mean_confidence": 0.0,
                "resampled": False,
                "reason": "empty_generation",
            }

        # 2. Score the greedy response
        greedy_record = self.extractor.analyze_text(greedy_text)
        greedy_conf = greedy_record.mean_top1_prob

        # Find lowest confidence position
        if not greedy_record.tokens:
            return {
                "text": greedy_text,
                "mean_confidence": greedy_conf,
                "resampled": False,
                "reason": "no_token_analysis",
            }

        min_idx = int(np.argmin([t.top1_prob for t in greedy_record.tokens]))

        # 3. Estimate the truncation point in character space
        # Approximate by splitting on token strings
        token_strs = [t.token_str for t in greedy_record.tokens[:min_idx]]
        prefix_text = "".join(token_strs)

        # Re-generate K times with temperature from that prefix
        full_prefix = prompt + prefix_text
        branches = []

        for _ in range(K):
            resp = client.post("/api/generate", json={
                "model": model,
                "prompt": full_prefix,
                "options": {
                    "num_predict": max_new_tokens - min_idx,
                    "temperature": 0.8,
                },
                "stream": False,
            })
            resp.raise_for_status()
            branch_data = resp.json()
            branch_text = prefix_text + branch_data.get("response", "")

            # Score the branch
            try:
                branch_record = self.extractor.analyze_text(branch_text)
                branch_conf = branch_record.mean_top1_prob
            except Exception:
                branch_conf = 0.0

            branches.append({
                "text": branch_text,
                "mean_confidence": branch_conf,
            })

        # 4. Select best
        branches.sort(key=lambda b: b["mean_confidence"], reverse=True)
        best = branches[0]

        return {
            "text": best["text"],
            "mean_confidence": best["mean_confidence"],
            "resampled": True,
            "resample_position": min_idx,
            "original_confidence": greedy_conf,
            "improvement": best["mean_confidence"] - greedy_conf,
            "n_branches": K,
            "original_text": greedy_text,
        }
