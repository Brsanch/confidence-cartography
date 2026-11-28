"""CLI for confidence cartography.

Usage:
    cartography scan my_notes.md --backend huggingface --model EleutherAI/pythia-160m
    cartography scan research.pdf --backend ollama --model llama3.1:8b
    cartography compare "version A text" "version B text"
    cartography info config.yaml
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Optional

import typer
from rich.console import Console
from rich.table import Table

app = typer.Typer(
    name="cartography",
    help="Confidence Cartography — teacher-forced confidence analysis toolkit.",
)
console = Console()


def _load_config(config_path: str = "config.yaml") -> dict:
    """Load config, falling back to defaults if file doesn't exist."""
    import yaml
    path = Path(config_path)
    if path.exists():
        with open(path) as f:
            return yaml.safe_load(f)
    return {
        "backend": "huggingface",
        "huggingface": {"model_name": "EleutherAI/pythia-160m", "dtype": "float32"},
        "ollama": {"base_url": "http://localhost:11434", "model": "llama3.1:8b"},
    }


@app.command()
def scan(
    file_path: str = typer.Argument(..., help="Path to file to analyze"),
    backend: Optional[str] = typer.Option(None, help="Backend: 'huggingface' or 'ollama'"),
    model: Optional[str] = typer.Option(None, help="Model name/ID"),
    config: str = typer.Option("config.yaml", help="Path to config.yaml"),
    output: Optional[str] = typer.Option(None, "--output", "-o", help="Output JSONL path"),
    show_flags: bool = typer.Option(True, help="Show transmissibility flags"),
):
    """Analyze a text file and show per-token confidence."""
    from .extractor import create_extractor
    from .flags import flag_transmissibility
    from .schema import save_records

    cfg = _load_config(config)

    # Override config with CLI args
    if backend:
        cfg["backend"] = backend
    if model:
        if cfg["backend"] == "huggingface":
            cfg["huggingface"]["model_name"] = model
        else:
            cfg["ollama"]["model"] = model

    console.print(f"[bold]Backend:[/bold] {cfg['backend']}")

    extractor = create_extractor(cfg)
    path = Path(file_path)

    if not path.exists():
        console.print(f"[red]File not found: {path}[/red]")
        raise typer.Exit(1)

    text = path.read_text(encoding="utf-8", errors="replace")

    # For large files, chunk into paragraphs
    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    if not paragraphs:
        paragraphs = [text]

    console.print(f"[bold]Analyzing {len(paragraphs)} paragraphs from {path.name}...[/bold]")

    records = []
    for i, para in enumerate(paragraphs):
        if len(para) < 10:
            continue
        # Truncate very long paragraphs to avoid OOM
        if len(para) > 2000:
            para = para[:2000]
        try:
            record = extractor.analyze_text(
                para, category="scan", label=f"{path.stem}_para_{i}"
            )
            records.append(record)

            # Display results
            flags = flag_transmissibility(record) if show_flags else []
            flag_str = ", ".join(flags) if flags else "none"

            table = Table(title=f"Paragraph {i + 1}")
            table.add_column("Metric", style="cyan")
            table.add_column("Value", style="green")
            table.add_row("Text", para[:80] + ("..." if len(para) > 80 else ""))
            table.add_row("Mean Confidence", f"{record.mean_top1_prob:.4f}")
            table.add_row("Std Confidence", f"{record.std_top1_prob:.4f}")
            table.add_row("Mean Entropy", f"{record.mean_entropy:.2f} bits")
            table.add_row("Min Confidence", f"{record.min_confidence_value:.4f} @ '{record.min_confidence_token}'")
            table.add_row("Tokens", str(record.num_tokens))
            table.add_row("Flags", flag_str)
            table.add_row("Backend", record.backend)
            console.print(table)
            console.print()

        except Exception as e:
            console.print(f"[yellow]  Skipping paragraph {i + 1}: {e}[/yellow]")

    # Save output
    if output:
        save_records(records, Path(output))
        console.print(f"[green]Saved {len(records)} records to {output}[/green]")

    console.print(f"\n[bold]Summary: {len(records)} paragraphs analyzed[/bold]")
    if records:
        import numpy as np
        confs = [r.mean_top1_prob for r in records]
        console.print(f"  Mean confidence: {np.mean(confs):.4f} +/- {np.std(confs):.4f}")
        console.print(f"  Range: [{np.min(confs):.4f}, {np.max(confs):.4f}]")


@app.command()
def compare(
    text_a: str = typer.Argument(..., help="First text version"),
    text_b: str = typer.Argument(..., help="Second text version"),
    backend: Optional[str] = typer.Option(None, help="Backend: 'huggingface' or 'ollama'"),
    model: Optional[str] = typer.Option(None, help="Model name/ID"),
    config: str = typer.Option("config.yaml", help="Path to config.yaml"),
):
    """Compare confidence between two text versions."""
    from .extractor import create_extractor
    from .flags import compare_and_flag

    cfg = _load_config(config)
    if backend:
        cfg["backend"] = backend
    if model:
        if cfg["backend"] == "huggingface":
            cfg["huggingface"]["model_name"] = model
        else:
            cfg["ollama"]["model"] = model

    extractor = create_extractor(cfg)
    result = extractor.compare_versions(text_a, text_b)

    rec_a = result["record_a"]
    rec_b = result["record_b"]
    flags = compare_and_flag(rec_a, rec_b)

    table = Table(title="Version Comparison")
    table.add_column("", style="cyan")
    table.add_column("Version A", style="green")
    table.add_column("Version B", style="yellow")

    table.add_row("Text", text_a[:60], text_b[:60])
    table.add_row("Mean Confidence", f"{rec_a.mean_top1_prob:.4f}", f"{rec_b.mean_top1_prob:.4f}")
    table.add_row("Mean Entropy", f"{rec_a.mean_entropy:.2f}", f"{rec_b.mean_entropy:.2f}")
    table.add_row("Tokens", str(rec_a.num_tokens), str(rec_b.num_tokens))
    console.print(table)

    console.print(f"\n[bold]Confidence Ratio (A/B):[/bold] {flags['confidence_ratio']:.4f}")
    if flags["combined_flags"]:
        console.print(f"[red]Flags: {', '.join(flags['combined_flags'])}[/red]")
    else:
        console.print("[green]No transmissibility flags raised.[/green]")


@app.command()
def info(
    config: str = typer.Option("config.yaml", help="Path to config.yaml"),
):
    """Show current configuration."""
    cfg = _load_config(config)
    console.print("[bold]Confidence Cartography KB Configuration[/bold]")
    console.print_json(json.dumps(cfg, indent=2))


if __name__ == "__main__":
    app()
