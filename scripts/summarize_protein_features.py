#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = [
#   "g2papi>=0.1.0",
#   "pandas>=2.0",
# ]
# ///
"""Summarize residue-level protein features from Broad G2P."""

from __future__ import annotations

import argparse
from pathlib import Path

import g2papi
import pandas as pd

RESIDUE_DETAIL_COLS = [
    "residueId",
    "AA",
    "Secondary structure (PDBe/SIFTS)",
    "Secondary structure (DSSP 3-state)*",
    "Accessible surface area (Å²)*",
    "AlphaFold confidence (pLDDT)",
    "Domain (UniProt)",
    "Active site (UniProt)",
    "Binding site (UniProt)",
    "Phosphorylation",
    "Acetylation",
    "Disease-associated PTMs",
    "fpocket: druggability score*",
    "af2bind: binding probability*",
    "p2rank: pocket probability*",
]


def parse_residue_range(spec: str) -> tuple[int, int]:
    if "-" in spec:
        start_s, end_s = spec.split("-", 1)
        return int(start_s), int(end_s)
    val = int(spec)
    return val, val


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gene", required=True, help="HGNC gene symbol (e.g. TP53)")
    parser.add_argument("--uniprot", required=True, help="UniProtKB accession (e.g. P04637)")
    parser.add_argument("--residues", help="Optional 1-based residue or range (e.g. 595-605)")
    parser.add_argument("--out", type=Path, help="Optional output TSV/CSV path")
    args = parser.parse_args()

    df = g2papi.get_protein_features(args.gene, args.uniprot)
    print(f"gene={args.gene} uniprot={args.uniprot} length={len(df)} columns={len(df.columns)}")

    if args.residues:
        start, end = parse_residue_range(args.residues)
        sub = df[(df["residueId"] >= start) & (df["residueId"] <= end)]
        cols = [c for c in RESIDUE_DETAIL_COLS if c in sub.columns]
        out_df = sub[cols]
        print(f"\nresidues={start}-{end} (rows={len(out_df)}):")
        print(out_df.astype(object).fillna("-").to_string(index=False))
    else:
        out_df = df
        if "AlphaFold confidence (pLDDT)" in df.columns:
            plddt = pd.to_numeric(df["AlphaFold confidence (pLDDT)"], errors="coerce")
            print(
                f"pLDDT: mean={plddt.mean():.1f} median={plddt.median():.1f} "
                f"high_conf(>=70)={(plddt >= 70).sum()}/{len(df)}"
            )
        if "Secondary structure (DSSP 3-state)*" in df.columns:
            print("\nDSSP 3-state counts:")
            print(df["Secondary structure (DSSP 3-state)*"].fillna("None").value_counts().to_string())
        if "Domain (UniProt)" in df.columns:
            domains = df["Domain (UniProt)"].dropna().unique().tolist()
            print(f"\nUniProt domains ({len(domains)}): {domains}")
        for col in ("Phosphorylation", "Acetylation", "Methylation", "Disease-associated PTMs"):
            if col in df.columns:
                print(f"{col}: {df[col].notna().sum()} annotated residues")

    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        sep = "\t" if args.out.suffix == ".tsv" else ","
        out_df.to_csv(args.out, sep=sep, index=False)
        print(f"\nwrote={args.out}")


if __name__ == "__main__":
    main()
