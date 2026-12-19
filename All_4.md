# The corrected Bruce–Vincent experiment as a method for determining electrolyte diffusion resistance: current and temperature limits in Li|Li cells

**Marcin Kwidziński**  
Tangram Battery Sp. z o.o., Pruszków, Poland  
ORCID: [0009-0007-6427-6523](https://orcid.org/0009-0007-6427-6523)

## Abstract

The Bruce–Vincent steady-state current fraction is often interpreted as the lithium transference number, even though that interpretation is inappropriate for concentrated electrolytes. After interfacial correction, however, the zero-current fraction has a direct and useful meaning: it determines the ratio of electrolyte diffusion resistance to ohmic resistance in linear response. This study asks how long that diffusion resistance remains approximately constant as current increases and a concentration gradient develops. A numerical benchmark uses published concentration-dependent transport properties for 1.0 M LiPF₆ in EC:EMC, EC:DMC and EMC:FEC from −10 to 50 °C. At 25 °C and an effective separator length of 500 µm, the constant-resistance approximation first reaches 5% absolute relative error at 9.01, 8.59 and 5.30 mA cm⁻², respectively. The results isolate the error caused by neglecting concentration dependence from experimental uncertainty. When both the corrected fraction and the ohmic resistance are available, a single symmetric cell can therefore provide the linear-response diffusion resistance needed for low-current electrolyte screening without separately determining the diffusivity, transference number or thermodynamic factor.

## 1. Introduction

The Bruce–Vincent (BV) method measures the current sustained by a symmetric cell after concentration polarization develops [1,2]. Its interpretation as a measurement of the cation transference number is generally inappropriate for concentrated electrolytes [3–5]. Yet the same experiment measures a quantity of direct practical interest: how much resistance concentration polarization adds to the electrolyte in the limit of small current.

Predicting this contribution over a wide current range usually requires concentration-dependent salt diffusivity, transference number and thermodynamic factor [6]. Obtaining these properties at several temperatures requires substantially more experimental work than characterizing a single electrolyte composition [7]. For rapid electrolyte comparison, the more relevant question is how far the diffusion resistance measured at the initial concentration remains nearly constant as a concentration gradient develops.

This study evaluates the constant linear-response diffusion resistance against a one-dimensional concentrated-solution reference model. The approximation is parameterized directly from the published correlations at the nominal concentration. The benchmark thus isolates the effect of neglecting concentration dependence, not the precision of a particular measurement technique.

## 2. Theory and methods

### 2.1. What a single cell determines

Consider a symmetric Li|Li cell with a uniformly wetted separator of thickness $L$, porosity $\varepsilon$ and tortuosity factor $\tau$. The effective length is $L_e=LN_M$, where $N_M=\tau/\varepsilon$ is the MacMullin number. All resistances are area-specific, $r=AR$, where $A$ is the active area and $i=I/A$. Subscript 0 denotes the uniform composition $c_0$ at a given temperature.

For small potentiostatic polarization, let $r_{\Omega,0}$ be the high-frequency electrolyte resistance after removal of series contributions. The steady-state electrolyte resistance follows from $\Delta V/i_{ss}$ after subtraction of the same series contributions and the combined steady-state resistance of both lithium interfaces. In linear response the corrected current fraction (in the zero-current limit) $\rho_+$ gives [2,4,5]

$$\rho_+=\frac{r_{\Omega,0}}{r_{\Omega,0}+r_{D,0}},\qquad \mathrm{Ne}_0=\rho_+^{-1}-1,\qquad r_{D,0}=r_{\Omega,0}\mathrm{Ne}_0.\tag{1}$$

Here $r_{D,0}$ is the electrolyte diffusion resistance and $\mathrm{Ne}_0$ the Newman number. Neither the separator transport factor nor an independent diffusivity measurement is needed to obtain $r_{D,0}$ in this cell. For comparison across geometries, the diffusion resistance per effective length is

$$\frac{r_{D,0}}{L_e}=\frac{\mathrm{Ne}_0}{\kappa_0},\qquad \kappa_0=\frac{L_e}{r_{\Omega,0}}.\tag{2}$$

Thus, impedance measurements before and at steady polarization can support a single-cell temperature series. Alternatively, broadband impedance alone can yield $r_{D,0}$ if the low-frequency diffusion contribution is resolved and separated from stable interfacial processes. A calibrated conductivity cell can improve the precision of $\kappa_0$ with little extra work, but is not essential when $L_e$ and the series correction are known.

### 2.2. Reference diffusion resistance

The reference calculation uses an isothermal 1:1 electrolyte, neglecting convection and volume changes. In the effective coordinate $0\le x\le L_e$, the plating electrode is at $x=0$ and the stripping electrode at $L_e$. For current density magnitude $i>0$, zero net anion flux and salt conservation require

$$\frac{dc}{dx}=\frac{i(1-t_+^0)}{FD_\pm},\qquad \langle c\rangle=c_0.\tag{3}$$

Here $t_+^0$ is the solvent-fixed cation transference number, $D_\pm$ the binary salt diffusivity and brackets denote a spatial mean. Using the molarity-based thermodynamic factor $\chi$ of Ref. [7], the concentration contribution to the potential difference on the Li/Li⁺ scale gives the steady-state **secant** diffusion resistance

$$r_D(i)=\frac{\Delta V_D}{i}=\frac{2RT}{Fi}\int_{c_{\min}}^{c_{\max}}(1-t_+^0)\chi\,\frac{dc}{c}=L_e\langle g(c,T)\rangle,\tag{4}$$

$$g(c,T)=\frac{2RT(1-t_+^0)^2\chi}{F^2D_\pm c}=\frac{\mathrm{Ne}(c,T)}{\kappa(c,T)}.\tag{5}$$

$F$ and $R$ are the Faraday and gas constants and $T$ is absolute temperature. Equations use SI units; resistances are reported in Ω cm² and current densities in mA cm⁻². Equation (4) excludes any change in the ohmic drop as the profile develops. It is not a differential resistance about a biased state.

### 2.3. Constant-resistance approximation and numerical benchmark

The single-cell approximation holds the diffusion resistance constant at its linear-response value, $r_{D,0}$, from Eq. (1). It requires no separate values of $D_\pm$, $t_+^0$ or $\chi$.

The temperature-dependent correlations of Landesfeind and Gasteiger [7, Table II] were evaluated for 1.0 M LiPF₆ in EC:EMC (3:7), EC:DMC (1:1) and EMC:FEC (19:1), by mass. EC, EMC, DMC and FEC denote ethylene carbonate, ethyl methyl carbonate, dimethyl carbonate and fluoroethylene carbonate. Temperatures ranged from −10 to 50 °C. The effective length was 500 µm.

For $h=D_\pm/(1-t_+^0)$, the endpoints satisfy $\int_{c_{\min}}^{c_{\max}}(c-c_0)h\,dc=0$ and $iL_e=F\int_{c_{\min}}^{c_{\max}}h\,dc$. Setting $c_{\min}=0$ determines the reference limiting current directly. At lower currents the two constraints were solved using tabulated integrals and a bracketed root finder.

To define the reference limit outside 0.1–3.0 M, $t_+^0$ was held at the nearest boundary, $D_\pm$ followed its fitted expression and $\chi$ was continued linearly to unity at zero concentration and held constant above 3.0 M. Holding $D_\pm$ at the nearest boundary instead changed the limiting current by at most 0.42%. No such continuation was required for the dimensional 5% error thresholds.

The sole error metric was $\epsilon_D=100(r_{D,0}/r_D^{ref}-1)$ in percent. The grid spanned $i/i_{\lim}=0.005$ to $0.600$ in steps of $0.005$ (120 current fractions), over which every reference profile remained within 0.1–3.0 M. The first crossing of the 5% absolute error threshold from zero was refined by root finding.

## 3. Results and discussion

### 3.1. The current fraction alone does not rank electrolytes

At 25 °C, EC:EMC and EC:DMC have nearly identical corrected fractions (0.310 and 0.315), yet their diffusion resistances are 12.19 and 9.19 Ω cm², respectively (Figure 1). The higher conductivity of EC:DMC (1.18 versus 0.91 S m⁻¹) accounts for the difference. EMC:FEC has the lowest conductivity (0.55 S m⁻¹), but its larger corrected fraction of 0.542 gives the smallest diffusion resistance, 7.64 Ω cm². For electrolyte screening, Eq. (2) captures both effects.

![Figure 1](figures/Figure1.png)

*Figure 1. (a) Schematic of salt depletion and enrichment in a polarized symmetric cell; shading is qualitative. (b) Corrected BV current fraction and (c) linear-response diffusion resistance calculated from the reference correlations at 1.0 M and $L_e=500$ µm. Symbols are shown every 5 °C and represent calculations, not measurements.*

### 3.2. Accuracy at finite current

The small-current accuracy of the constant-resistance approximation follows from salt conservation rather than from weak concentration dependence of each transport property. For smooth $g$ and $\delta c=c-c_0$, Eq. (3) gives $\langle\delta c\rangle=0$. Consequently,

$$\langle g\rangle-g(c_0)=\tfrac12g''(c_0)\langle\delta c^2\rangle+O(\langle|\delta c|^3\rangle).\tag{6}$$

Since $\delta c$ is initially proportional to $i$, the leading error is quadratic. The curvature of the diffusion resistivity and the concentration variation both matter. Low diffusion resistance does not imply a wide current range of validity.

At 25 °C and $0.10i_{\lim}$, the constant-resistance approximation underestimates diffusion resistance by 0.22% in EC:EMC, 0.34% in EC:DMC and 0.86% in EMC:FEC. Across the full temperature grid through this current fraction, the largest absolute errors are 0.45%, 0.66% and 3.02%, respectively, all at −10 °C. Thus, a common normalized current cutoff does not guarantee the same accuracy across formulations.

![Figure 2](figures/Figure2.png)

*Figure 2. High-resolution map (1 °C temperature step, 0.005 normalized current step) of the absolute relative error in electrolyte diffusion resistance when holding $r_D$ constant at $r_{D,0}$. Current is normalized by the concentration-dependent reference limiting current at each temperature. Cyan solid lines mark the 2% error contour and green dashed lines mark the 5% error contour.*

### 3.3. Current limits for practical comparison

Figure 2 gives the error in normalized-current coordinates. For practical use, Table 1 reports the dimensional current density at which $\epsilon_D$ first reaches 5%. For the same homogeneous-separator model and temperature, each threshold scales as $500\,\mu\mathrm m/L_e$ relative to the tabulated value because Eq. (3) depends on $iL_e$ in the effective coordinate.

**Table 1.** Current density (mA cm⁻²) at the first 5% absolute diffusion resistance error threshold for $L_e=500$ µm.

| Solvent mixture | −10 °C | 25 °C | 50 °C |
|---|---:|---:|---:|
| EC:EMC (3:7) | 1.56 | 9.01 | 17.64 |
| EC:DMC (1:1) | 1.59 | 8.59 | 22.11 |
| EMC:FEC (19:1) | 0.79 | 5.30 | 15.92 |

For example, 4 mA cm⁻² at 25 °C lies below the 5% threshold for all three formulations (corresponding to 44%, 47% and 75% of the threshold for EC:EMC, EC:DMC and EMC:FEC, respectively). At −10 °C, however, the same current exceeds the 5% threshold for all three. These are model comparisons, not recommended polarization amplitudes.

The practical consequence is that existing symmetric-cell measurements containing both a corrected steady-state current fraction and an ohmic resistance can be reinterpreted through Eqs. (1) and (2) as linear-response diffusion-resistance measurements. Within the tabulated current–temperature range, the result can then be used for electrolyte screening without separately establishing its current independence in each case. This does not remove the need to obtain the corrected fraction in the linear-response limit or to verify that interfacial and other series contributions have been removed consistently.

The reference correlations carry experimental uncertainty, particularly at −10 °C [7]. Lithium interfacial evolution may also obscure the electrolyte contribution [8]. A temperature series should therefore include equilibration, checks at more than one small perturbation amplitude and a return to a reference temperature to detect drift. The one-cell requirement describes the minimum configuration, not a substitute for independent replicates. The present separator calculation does not validate transient corrections, distributed reactions in porous electrodes or high-current full-cell predictions.

## 4. Conclusions

The corrected BV current fraction is useful even when it does not measure the true lithium transference number. Together with the electrolyte ohmic resistance it determines the linear-response diffusion resistance without independent knowledge of salt diffusivity or thermodynamic nonideality. Salt conservation suppresses the first-order error at finite current, so the diffusion resistance remains within 5% of its linear-response value up to 5.30–9.01 mA cm⁻² at 25 °C and 0.79–1.59 mA cm⁻² at −10 °C ($L_e=500$ µm), scaling inversely with $L_e$. Within this current range, the single-cell approximation supports rapid electrolyte screening and can supply an electrolyte diffusion correction in solid-state diffusion measurements when the steady-state assumption applies.

## Data and code availability

All the code used in preparing this study is available in the GitHub repository: https://github.com/MarcinK00/Bruce_Vincent_revisited.

## Declaration of AI assistance

The manuscript text, numerical code, calculations, figures, tables and the schematic in Figure 1a were generated by AI, and the AI-assisted material was then reviewed and revised iteratively by AI. The author's contribution was the initial research idea, management of the scope of the work and of the final result, and a review of the manuscript in which only minor changes were introduced. The author takes responsibility for the final content.

## References

1. P. G. Bruce and C. A. Vincent, *J. Electroanal. Chem. Interfacial Electrochem.* **225**, 1–17 (1987). https://doi.org/10.1016/0022-0728(87)80001-3
2. J. Evans, C. A. Vincent and P. G. Bruce, *Polymer* **28**, 2324–2328 (1987). https://doi.org/10.1016/0032-3861(87)90394-6
3. P. G. Bruce, M. T. Hardgrave and C. A. Vincent, *Solid State Ionics* **53–56**, 1087–1094 (1992). https://doi.org/10.1016/0167-2738(92)90295-Z
4. N. P. Balsara and J. Newman, *J. Electrochem. Soc.* **162**, A2720–A2722 (2015). https://doi.org/10.1149/2.0651514jes
5. D. M. Pesko et al., *J. Electrochem. Soc.* **164**, E3569–E3575 (2017). https://doi.org/10.1149/2.0581711jes
6. J. Newman and K. E. Thomas-Alyea, *Electrochemical Systems*, 3rd ed., Wiley (2004). ISBN: 0471478423
7. J. Landesfeind and H. A. Gasteiger, *J. Electrochem. Soc.* **166**, A3079–A3097 (2019). https://doi.org/10.1149/2.0571912jes
8. H. K. Bergstrom, K. D. Fong and B. D. McCloskey, *J. Electrochem. Soc.* **168**, 060543 (2021). https://doi.org/10.1149/1945-7111/ac0994
