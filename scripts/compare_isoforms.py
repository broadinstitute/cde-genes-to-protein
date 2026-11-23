#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = [
#   "pandas>=2.0",
#   "requests>=2.31",
# ]
# ///
"""Align canonical vs. alternative UniProt isoforms via Broad G2P REST API."""

from __future__ import annotations

import argparse
from io import StringIO
from pathlib import Path

import pandas as pd
import requests

ALIGNMENT_URL = (
    "https://g2p.broadinstitute.org/api/gene/{gene}/protein/{canonical}/{alt}/alignment"
)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gene", required=True, help="HGNC gene symbol (e.g. TP53)")
    parser.add_argument("--canonical", required=True, help="Canonical isoform (e.g. P04637-1)")
    parser.add_argument("--alt", required=True, help="Alternative isoform (e.g. P04637-2)")
    parser.add_argument("--out", type=Path, help="Optional output TSV/CSV path")
    args = parser.parse_args()

    url = ALIGNMENT_URL.format(gene=args.gene, canonical=args.canonical, alt=args.alt)
    resp = requests.get(url, timeout=30)
    resp.raise_for_status()
    df = pd.read_csv(StringIO(resp.text), sep="\t")

    alt_aa_col = f"Aligned AA ({args.alt})"
    same = (df["AA"] == df[alt_aa_col]).sum()
    gaps = df[alt_aa_col].isna().sum() + (df[alt_aa_col] == "-").sum()
    mismatches = len(df) - same - gaps

    print(
        f"gene={args.gene} canonical={args.canonical} alt={args.alt} "
        f"positions={len(df)} identical={same} mismatches={mismatches} gaps={gaps}"
    )
    divergent = df[df["AA"] != df[alt_aa_col]]
    print(f"\ndivergent_positions={len(divergent)} (showing first 15):")
    print(divergent.head(15).astype(object).fillna("-").to_string(index=False))

    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        sep = "\t" if args.out.suffix == ".tsv" else ","
        df.to_csv(args.out, sep=sep, index=False)
        print(f"\nwrote={args.out}")


if __name__ == "__main__":
    main()
