#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = [
#   "g2papi>=0.1.0",
#   "pandas>=2.0",
# ]
# ///
"""Fetch gene-transcript-protein isoform-structure mapping from Broad G2P."""

from __future__ import annotations

import argparse
from pathlib import Path

import g2papi


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gene", required=True, help="HGNC gene symbol (e.g. BRCA1)")
    parser.add_argument("--uniprot", required=True, help="UniProtKB accession (e.g. P38398)")
    parser.add_argument("--out", type=Path, help="Optional output TSV/CSV path")
    args = parser.parse_args()

    df = g2papi.get_gene_transcript_protein_isoform_structure(args.gene, args.uniprot)
    print(f"gene={args.gene} uniprot={args.uniprot} rows={len(df)}")
    print("isoforms:", df["UniProt Isoform"].dropna().unique().tolist())

    pdb_series = df["PDB Ids"].dropna().astype(str).str.split(",")
    pdbs = sorted({p.strip() for items in pdb_series for p in items if p.strip()})
    print(f"unique_pdb_count={len(pdbs)} sample_pdbs={pdbs[:15]}")
    print("\npreview:")
    print(df.head(10).to_string(index=False))

    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        sep = "\t" if args.out.suffix == ".tsv" else ","
        df.to_csv(args.out, sep=sep, index=False)
        print(f"\nwrote={args.out}")


if __name__ == "__main__":
    main()
