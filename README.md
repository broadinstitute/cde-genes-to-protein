# Genes 2 Proteins CDE

A [CDE Workbench](https://github.com/broadinstitute/cde-workbench) environment for the Broad Institute's **[Genomics 2 Proteins (G2P) Portal](https://g2p.broadinstitute.org/)**.

Unlike static-dataset demos, this CDE queries the live G2P REST API via `g2papi` and `requests`—no GCS mount is required. It pairs a `cde.yaml` manifest (skills, system prompt, and 5 starter prompts) with self-contained Python scripts that run via `uv run`.

---

## Starter Prompts

| # | Prompt | What it produces |
|---|---|---|
| 1 | **Map BRCA1 to 3D structures** | Ensembl/RefSeq transcripts, UniProt isoforms, and PDB IDs for `BRCA1` (`P38398`), saved under `~/experiments` |
| 2 | **Summarize TP53 protein features** | UniProt domains, DSSP 3-state secondary structure counts, AlphaFold pLDDT summary, and PTM counts for `TP53` (`P04637`) |
| 3 | **Annotate BRAF V600 region** | Residue-by-residue table (`595–605`) for `BRAF` (`P15056`) with secondary structure, ASA, pLDDT, PTMs, and pocket scores |
| 4 | **Compare TP53 isoforms** | Sequence alignment of canonical `P04637-1` vs. `P04637-2`, summarizing identical, mismatched, and gapped positions |
| 5 | **Plot EGFR protein landscape** | Multi-track PNG across `EGFR` (`P00533`) showing AlphaFold pLDDT, phosphorylation, disease PTMs, binding sites, and `p2rank` pockets |

---

## Scripts

Every script uses PEP 723 inline metadata (`# /// script`), so `uv run` installs its dependencies (`g2papi`, `pandas`, `matplotlib`, `requests`) automatically on first run.

### 1. Gene → Transcript → Isoform → 3D Structure Map
```bash
uv run scripts/map_gene_structures.py --gene BRCA1 --uniprot P38398 --out ~/experiments/brca1_map.tsv
```
Queries `GET /api/gene/{gene}/protein/{uniprot}/gene-transcript-protein-isoform-structure-map`.

### 2. Residue-Level Protein Features (Summary or Window)
```bash
# Whole-protein summary (pLDDT, DSSP 3-state, UniProt domains, PTM counts)
uv run scripts/summarize_protein_features.py --gene TP53 --uniprot P04637

# Inspect a specific residue or range (1-based residueId)
uv run scripts/summarize_protein_features.py --gene BRAF --uniprot P15056 --residues 595-605
```
Queries `GET /api/gene/{gene}/protein/{uniprot}/protein-features`.

### 3. Canonical vs. Alternative Isoform Alignment
```bash
uv run scripts/compare_isoforms.py --gene TP53 --canonical P04637-1 --alt P04637-2 --out ~/experiments/tp53_isoforms.tsv
```
Queries `GET /api/gene/{gene}/protein/{canonical}/{alt}/alignment`.

### 4. Residue-Level Landscape Plot
```bash
uv run scripts/plot_protein_landscape.py --gene EGFR --uniprot P00533 --out ~/experiments/egfr_landscape.png
```
Defaults to `~/experiments/protein_landscape.png` when `--out` is omitted.

---

## References & Citation

- **Portal:** https://g2p.broadinstitute.org/
- **Swagger API Docs:** https://g2p.broadinstitute.org/api-docs/
- **Python Client:** https://github.com/broadinstitute/g2papi

If you use the G2P Portal data in published work, please cite:
> Kwon, S., Safer, J., Nguyen, D.T. *et al.* Genomics 2 Proteins portal: a resource and discovery tool for linking genetic screening outputs to protein sequences and structures. *Nat Methods* **21**, 1947–1957 (2024). https://doi.org/10.1038/s41592-024-02409-0
