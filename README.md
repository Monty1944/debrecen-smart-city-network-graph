# Debrecen Smart City Collaboration Network Graph

This repository contains the Python code used to reproduce the collaboration network visualisation reported in the article on smart city governance in Debrecen, Hungary.

The script reads an edge list derived from the Debrecen smart city projects and initiatives dataset, constructs an undirected weighted collaboration network, classifies organisations by helix category, and exports the final figure in both PNG and SVG formats.

## Repository contents

- `reproduce_debrecen_network_graph_nonoverlap.py` – main script used to generate the final network figure
- `requirements.txt` – Python dependencies
- `LICENSE` – open-source software licence
- `CITATION.cff` – citation metadata for GitHub
- `.gitignore` – standard ignores for Python and generated outputs

## Input data

The script expects the following input file:

- `sc_network_edges_full.csv`

This CSV file should contain the collaboration edge list used to build the network. The script currently expects the following columns:

- `Source`
- `Target`
- `Weight`
- `RowIDs`

The underlying dataset is archived on Zenodo:

- Debrecen (Hungary) city smart city projects and initiatives dataset (2007–2025)
- DOI: `10.5281/zenodo.18436325`

If the CSV is not stored in the same local path as in the original working environment, update the `INPUT_CSV` variable in the script before running it.

## Outputs

Running the script produces:

- `debrecen_smart_city_collaboration_network_labels_adjusted.png`
- `debrecen_smart_city_collaboration_network_labels_adjusted.svg`

## Requirements

The script was written in Python 3 and uses the following main packages:

- `matplotlib`
- `networkx`
- `numpy`
- `pandas`

Install them with:

```bash
pip install -r requirements.txt
```

## How to run

1. Place `sc_network_edges_full.csv` in the expected location, or edit the `INPUT_CSV` path in the script.
2. Run:

```bash
python reproduce_debrecen_network_graph_nonoverlap.py
```

3. The figure files will be written to the output paths defined in the script.

## Notes on reproducibility

This repository contains the code used to generate the published visualisation. The script includes:

- weighted graph construction from the project edge list
- organisation category assignment using rule-based classification
- spring-layout positioning with fixed anchors for key organisations
- label placement adjustments for improved readability
- export of publication-ready PNG and SVG figures

Because the script uses explicit input and output paths, users may wish to adapt these paths to their own local environment before execution.

## Suggested software availability statement

```text
Source code available from: https://github.com/Monty1944/debrecen-smart-city-network-graph
Archived software available from: https://doi.org/PLACEHOLDER_SOFTWARE_DOI
License: MIT License
```

## Suggested underlying data statement

```text
Underlying data are available from Zenodo: https://doi.org/10.5281/zenodo.18436325
```

## Citation

If you use this repository, please cite both:

1. the article in which the figure appears, and
2. the archived software release associated with this repository.
