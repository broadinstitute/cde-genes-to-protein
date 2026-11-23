#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = [
#   "g2papi>=0.1.0",
#   "matplotlib>=3.8",
#   "pandas>=2.0",
# ]
# ///
"""Plot residue-level pLDDT, domains, PTMs, and pocket predictions from Broad G2P."""

from __future__ import annotations

import argparse
from pathlib import Path

import g2papi
import matplotlib.pyplot as plt
import pandas as pd

DEFAULT_OUT = Path.home() / "experiments" / "protein_landscape.png"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gene", required=True, help="HGNC gene symbol (e.g. EGFR)")
    parser.add_argument("--uniprot", required=True, help="UniProtKB accession (e.g. P00533)")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT, help="Output PNG path")
    args = parser.parse_args()

    df = g2papi.get_protein_features(args.gene, args.uniprot)
    x = df["residueId"]
    plddt = pd.to_numeric(df["AlphaFold confidence (pLDDT)"], errors="coerce")

    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(12, 6), sharex=True, gridspec_kw={"height_ratios": [2, 1]}
    )

    ax1.plot(x, plddt, color="#2563eb", linewidth=1.1, label="AlphaFold pLDDT")
    ax1.axhline(70, color="#94a3b8", linestyle="--", linewidth=0.8, label="pLDDT = 70")
    ax1.set_ylabel("pLDDT")
    ax1.set_ylim(0, 105)
    ax1.set_title(f"{args.gene} ({args.uniprot}) — G2P Residue-Level Landscape")
    ax1.legend(loc="lower right", frameon=False)

    # Track 2: PTM sites, UniProt binding/active sites, and p2rank pockets
    tracks = [
        ("Phosphorylation", "#16a34a", 3, "Phosphorylation"),
        ("Disease-associated PTMs", "#dc2626", 2, "Disease PTM"),
        ("Binding site (UniProt)", "#9333ea", 1, "Binding site"),
    ]
    for col, color, yval, label in tracks:
        if col in df.columns:
            hits = df.loc[df[col].notna(), "residueId"]
            if len(hits):
                ax2.scatter(hits, [yval] * len(hits), color=color, s=14, label=label)

    if "p2rank: pocket probability*" in df.columns:
        p2 = pd.to_numeric(df["p2rank: pocket probability*"], errors="coerce")
        pocket_hits = df.loc[p2 >= 0.5, "residueId"]
        if len(pocket_hits):
            ax2.scatter(
                pocket_hits, [0] * len(pocket_hits), color="#ea580c", s=14, label="p2rank (>=0.5)"
            )

    ax2.set_yticks([0, 1, 2, 3])
    ax2.set_yticklabels(["p2rank", "Binding", "Disease PTM", "Phospho"])
    ax2.set_ylim(-0.6, 3.6)
    ax2.set_xlabel("Residue position (residueId)")
    ax2.legend(loc="upper right", ncol=4, frameon=False, fontsize=8)

    fig.tight_layout()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(args.out, dpi=150)
    print(f"wrote={args.out} length={len(df)}")


if __name__ == "__main__":
    main()
