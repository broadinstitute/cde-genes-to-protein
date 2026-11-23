# Genes 2 Proteins CDE

Genomics 2 Proteins (G2P) Portal CDE for [CDE Workbench](https://github.com/broadinstitute/cde-workbench): runnable Python scripts (`uv run`) querying the Broad Institute's [G2P Portal](https://g2p.broadinstitute.org/) via `g2papi` and REST endpoints, plus a `cde.yaml` manifest with skills and 5 starter prompts.

## Scripts

All scripts use PEP 723 inline dependencies (`# /// script`) and run via `uv run`:

- `scripts/map_gene_structures.py` — Gene → UniProt isoforms, Ensembl/RefSeq transcripts, and PDB IDs (`GET /api/gene/{gene}/protein/{uniprot}/gene-transcript-protein-isoform-structure-map`).
- `scripts/summarize_protein_features.py` — Residue-level protein features summary (domains, DSSP secondary structure, AlphaFold pLDDT, PTMs, druggability pockets) and optional residue-window inspection (`GET /api/gene/{gene}/protein/{uniprot}/protein-features`).
- `scripts/compare_isoforms.py` — Canonical vs. alternative UniProt isoform sequence alignment and divergence summary (`GET /api/gene/{gene}/protein/{canonical}/{alt}/alignment`).
- `scripts/plot_protein_landscape.py` — Plots AlphaFold pLDDT, UniProt domains, PTM sites, and binding pockets across residue positions to `~/experiments`.

## Quickstart

```bash
uv run scripts/map_gene_structures.py --gene BRCA1 --uniprot P38398
uv run scripts/summarize_protein_features.py --gene TP53 --uniprot P04637
uv run scripts/summarize_protein_features.py --gene BRAF --uniprot P15056 --residues 595-605
uv run scripts/compare_isoforms.py --gene TP53 --canonical P04637-1 --alt P04637-2
uv run scripts/plot_protein_landscape.py --gene EGFR --uniprot P00533
```

## References

- [Genomics 2 Proteins Portal](https://g2p.broadinstitute.org/)
- [G2P API Swagger Docs](https://g2p.broadinstitute.org/api-docs/)
- [broadinstitute/g2papi](https://github.com/broadinstitute/g2papi)
