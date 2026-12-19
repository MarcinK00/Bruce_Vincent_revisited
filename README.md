# Bruce–Vincent revisited

**The corrected Bruce–Vincent experiment as a determination method of electrolyte diffusion resistance: current and temperature limits in Li|Li cells**

Code and data accompanying the final manuscript by Marcin Kwidziński (Tangram Battery Sp. z o.o., Pruszków, Poland). The repository contains the code, benchmark data and figures needed to reproduce the published results.

## Overview

The Bruce–Vincent (BV) steady-state current fraction is often interpreted as the lithium transference number, although that interpretation is not appropriate for concentrated electrolytes. This repository accompanies a study that uses the *corrected* current fraction, together with the electrolyte ohmic resistance, to obtain the linear-response electrolyte diffusion resistance of a symmetric Li|Li cell, and then asks how far the current can be increased before that constant-resistance approximation breaks down.

The benchmark uses published concentration- and temperature-dependent transport properties for 1.0 M LiPF₆ in three electrolytes:

- EC:EMC (3:7 by mass)
- EC:DMC (1:1 by mass)
- EMC:FEC (19:1 by mass)

over −10 to 50 °C, with an effective separator length of 500 µm. The reference model is a one-dimensional concentrated-solution calculation; the approximation holds the diffusion resistance at its linear-response value. The main output is the relative error caused by neglecting concentration dependence, separately from experimental uncertainty.

At 25 °C the constant-resistance approximation first reaches 5% absolute relative error at 9.01, 8.59 and 5.30 mA cm⁻² for EC:EMC, EC:DMC and EMC:FEC, respectively. At −10 °C the corresponding thresholds are 1.56, 1.59 and 0.79 mA cm⁻².

## Main files

```text
.
├── solver.py                    # Cell model: endpoints, limiting current, reference r_D, error
├── landesfeind_properties.py    # published κ, D±, t+0 and χ correlations
├── run_simulations.py           # temperature/current sweep → data/*.csv
├── validate.py                  # independent quadrature, mesh and scaling checks
├── generate_figures.py          # Figures 1–3 from data/ and cell.png
├── build_pdf.py                 # optional: All_4.md → All_4.html/PDF
├── requirements.txt
├── cell.png                     # fixed schematic asset used in Figure 1a
├── All_4.md                     # manuscript source
├── All_4.tex                    # LaTeX version
├── All_4.pdf                    # compiled manuscript
├── All_4.html                   # HTML rendering of the manuscript
├── data/
│   ├── grid.csv
│   ├── windows.csv
│   ├── examples.csv
│   ├── maxima.csv
│   └── tests.csv
└── figures/
    ├── Figure1.png / .pdf / .svg
    ├── Figure2.png / .pdf / .svg
    └── Figure3.png / .pdf / .svg
```

## Requirements

- Python 3.12 or 3.13
- NumPy, SciPy, pandas and Matplotlib, pinned in `requirements.txt`
- Optional: Google Chrome or Microsoft Edge, for `build_pdf.py`

Create an environment and install the dependencies:

```sh
python -m venv .venv
# Windows PowerShell
.venv\Scripts\Activate.ps1
# macOS / Linux
# source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Reproducing the data and figures

Run the scripts from the repository root:

```sh
python run_simulations.py
python validate.py
python generate_figures.py
```

`run_simulations.py` reconstructs the benchmark on a 1 °C temperature grid (−10 to 50 °C, 61 temperatures) and 120 normalized current fractions (0.005–0.600) for the three electrolytes. It writes:

- `data/grid.csv`
- `data/windows.csv`
- `data/examples.csv`
- `data/maxima.csv`

`validate.py` reads `data/windows.csv` and `data/grid.csv` and writes `data/tests.csv` with independent adaptive-quadrature checks of current, salt mass and voltage, mesh-refinement and length-scaling tests, and checks of the stored 5% error thresholds.

`generate_figures.py` reads `data/windows.csv` and `data/grid.csv` and writes `figures/Figure1`, `Figure2` and `Figure3` in PNG, PDF and SVG. Figure 1a uses the fixed raster asset `cell.png`, which must remain in the repository root.

The sweep may take several minutes depending on hardware. The scripts use relative paths and assume they are run from the repository root.

### Optional: rebuild the manuscript PDF

```sh
python build_pdf.py
```

This converts `All_4.md` to `All_4.html` and `All_4.pdf` using headless Chrome or Edge. The browser executable path is currently set for Windows in `build_pdf.py`; edit it if your installation is elsewhere. The HTML loads KaTeX from a CDN, so an internet connection is needed when printing the PDF.

## What the code computes

The corrected current fraction ρ₊ and the linear-response diffusion resistance r_D,0 are related by

$$\rho_+ = \frac{r_{\Omega,0}}{r_{\Omega,0}+r_{D,0}},\qquad
\mathrm{Ne}_0 = \rho_+^{-1}-1,\qquad
r_{D,0} = r_{\Omega,0}\,\mathrm{Ne}_0,$$

where r_Ω,0 is the high-frequency electrolyte resistance and Ne₀ is the Newman number. The benchmark compares r_D,0 with the current-dependent secant diffusion resistance r_D^ref(i) of the reference model. The error metric is

$$\epsilon_D = 100\left(\frac{r_{D,0}}{r_D^{\mathrm{ref}}(i)}-1\right).$$

For a given current density i, `solver.py`:

1. builds the cumulative transport integrals from the concentration-dependent D±(c,T) and t₊⁰(c,T);
2. solves for the two endpoint concentrations that satisfy salt conservation and the applied current;
3. evaluates the reference diffusion resistance from the thermodynamic factor χ(c,T);
4. returns the endpoint concentrations, r_D^ref, r_D,0 and ε_D; the reference limiting current is available as `Cell.jlim`.

`landesfeind_properties.py` implements the correlations of Landesfeind and Gasteiger (2019, Table II) and the continuation rules used outside the fitted 0.1–3.0 M range: t₊⁰ is held at the nearest boundary, D± follows its fitted expression, and χ is continued linearly to unity at zero concentration and held constant above 3.0 M.

## Data files

| File | Rows | Contents |
|---|---:|---|
| `data/grid.csv` | 21,960 | Full benchmark: 3 electrolytes × 61 temperatures × 120 current fractions. Columns: `system`, `T_C`, `fraction`, `i_Acm2`, `cmin_M`, `cmax_M`, `in_fit`, `ref_ohmcm2`, `rD0_ohmcm2`, `err_pct`. `err_pct` is ε_D in percent. `in_fit` marks cases whose endpoint concentrations lie within 0.1–3.0 M. |
| `data/windows.csv` | 183 | Per-electrolyte, per-temperature summary. Columns include κ, D±, Ne₀, ρ₊, r_D,0, the reference limiting current, the first fit-boundary current, and the current at which \|ε_D\| first reaches 5% (in A cm⁻², mA cm⁻² and normalized fraction). |
| `data/examples.csv` | 3 | Selected rows at 25 °C and 0.10 i_lim, one per electrolyte. |
| `data/maxima.csv` | 12 | Maximum \|ε_D\| over all temperatures through normalized current fractions 0.10, 0.20, 0.30 and 0.45. |
| `data/tests.csv` | 915 | Independent numerical checks over all 61 temperatures: adaptive quadrature of current, salt mass and voltage, plus mesh-refinement and length-scaling checks at five current fractions per case. These verify the numerical solution, not the transport model or experiment. |

Notes:

- `rD0_ohmcm2` is the linear-response diffusion resistance; `ref_ohmcm2` is the reference secant diffusion resistance at the same current.
- `i_Acm2` is the applied current density; multiply by 1000 for mA cm⁻².
- The 5% thresholds in `windows.csv` are tabulated for L_e = 500 µm. For a homogeneous separator of another effective length, the current scales as 500 µm / L_e and the resistance scales inversely. This scaling does not apply directly to distributed porous-electrode geometries.

## Figures

- **Figure 1** — (a) schematic of salt depletion and enrichment in a polarized symmetric cell; (b) corrected BV current fraction ρ₊ versus temperature; (c) linear-response diffusion resistance r_D,0 versus temperature.
- **Figure 2** — absolute relative error \|ε_D\| versus temperature and normalized current for the three electrolytes, with 2% and 5% contours.
- **Figure 3** — current density at the first 5% absolute error threshold versus temperature for L_e = 500 µm.

The PDF versions use vector text and curves; Figure 1a contains the raster asset `cell.png`. The PNG versions are rendered at 360 dpi. The plotted curves are regenerated from the CSV data, not read from old figure files; Figure 1a uses the fixed asset `cell.png`.

## Validation

`validate.py` performs independent adaptive-quadrature checks of the current, salt mass and voltage, together with mesh-refinement and length-scaling tests, at five current fractions for every electrolyte and temperature. It also verifies that each stored 5% error threshold lies inside the fit range and reproduces the 5% error. `data/tests.csv` records the results; all discrepancies are below 1e-8 (worst case about 2.4e-9). The checks use the same property correlations, so they validate the numerical solution rather than the underlying transport model or experimental data.

## Model scope and limitations

- The reference model is isothermal and one-dimensional, uses concentrated-solution theory for a 1:1 electrolyte, and neglects convection and volume changes.
- The error metric isolates the effect of neglecting concentration dependence. It is not an experimental uncertainty budget.
- The corrected current fraction must be obtained in the linear-response limit, with series and interfacial contributions removed consistently.
- The 5% current thresholds are model comparisons for a homogeneous separator, not recommended polarization amplitudes.
- Lithium interfacial evolution, transient effects and distributed reactions in porous electrodes are outside the scope of the benchmark.

## AI assistance

In line with the manuscript's declaration, the manuscript text, numerical code, calculations, figures and the schematic in Figure 1a were generated with AI assistance. The AI-assisted material was reviewed and revised iteratively, and the author reviewed the final content and takes responsibility for it. `cell.png` is a fixed AI-generated asset included for reproducibility; it is not generated at runtime.
