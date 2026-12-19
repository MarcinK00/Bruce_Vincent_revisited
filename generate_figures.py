"""Build publication figures from data/ (A0 constant-resistance approximation only)."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, BoundaryNorm
from matplotlib.patches import Patch
from matplotlib.lines import Line2D
import numpy as np
import pandas as pd
from run_simulations import systems

ink = '#163246'
teal = '#037e78'
red = '#bd5032'
blue = '#315bb0'
colors = [teal, red, blue]
labels = ['EC:EMC (3:7)', 'EC:DMC (1:1)', 'EMC:FEC (19:1)']

plt.rcParams.update({
    'font.size': 10,
    'axes.spines.right': False,
    'axes.spines.top': False,
    'axes.titleweight': 'bold',
    'axes.titlepad': 10,
    'axes.titlesize': 11,
    'text.color': ink,
    'axes.labelcolor': ink,
    'axes.edgecolor': ink,
    'pdf.fonttype': 42,
    'legend.frameon': False,
    'lines.linewidth': 2.0,
})

w = pd.read_csv('data/windows.csv')
g = pd.read_csv('data/grid.csv')
Path('figures').mkdir(exist_ok=True)


def save(f, n):
    for ext in ['png', 'pdf', 'svg']:
        f.savefig(f'figures/Figure{n}.{ext}', bbox_inches='tight', dpi=360)
    plt.close(f)
    print(f'Saved figures/Figure{n}.png, .pdf and .svg')


def style_axes(a, title, y):
    a.set_title(title, loc='left', fontweight='bold', fontsize=10.5, pad=8)
    a.set_xlabel('Temperature / °C')
    a.set_ylabel(y)
    a.set_xlim(-12, 52)
    a.set_xticks(range(-10, 51, 10))
    a.grid(True, color='#e2e8ec', linestyle='--', linewidth=0.7)
    a.set_axisbelow(True)


def plot_series(a, key):
    for s, color, lab, m in zip(systems, colors, labels, 'os^'):
        d = w[w.system == s]
        a.plot(
            d.T_C,
            d[key],
            marker=m,
            markevery=5,
            ms=4.8,
            mec='white',
            mew=0.5,
            lw=2.0,
            color=color,
            label=lab,
            zorder=3,
        )


def fig1():
    with plt.rc_context({
        'axes.spines.right': True,
        'axes.spines.top': True,
        'xtick.direction': 'in',
        'ytick.direction': 'in',
        'xtick.top': True,
        'ytick.right': True,
    }):
        f, (a, b, c) = plt.subplots(
            1, 3, figsize=(11.6, 3.35), gridspec_kw={'width_ratios': [1.28, 1, 1]}
        )
        f.subplots_adjust(wspace=0.34, top=0.88, bottom=0.22, left=0.04, right=0.98)

        # Panel (a): Schematic cell illustration
        a.axis('off')
        a.set_title('(a)  One symmetric cell', loc='left', fontweight='bold', fontsize=10.5, pad=8)
        a.imshow(plt.imread('cell.png'), extent=(0.01, 0.99, 0.25, 0.90), aspect='auto')
        a.set(xlim=(0, 1), ylim=(0, 1))
        a.text(0.11, 0.93, 'Li plating', ha='center', va='bottom', fontsize=9, fontweight='bold')
        a.text(0.89, 0.93, 'Li stripping', ha='center', va='bottom', fontsize=9, fontweight='bold')
        a.annotate(
            '',
            (0.92, 0.26),
            (0.08, 0.26),
            arrowprops={'arrowstyle': '->', 'color': ink, 'lw': 1.2},
        )
        a.text(0.50, 0.175, 'Increasing salt concentration', ha='center', va='center', fontsize=8.8)
        a.text(
            0.50,
            0.035,
            r'$r_{D,0} = r_{\Omega,0}\,(\rho_+^{-1} - 1)$',
            ha='center',
            va='center',
            fontsize=11.5,
            color=teal,
            bbox=dict(boxstyle='round,pad=0.32', facecolor='#f0f7f6', edgecolor=teal, lw=0.9),
        )

        # Panel (b): Corrected BV fraction
        style_axes(b, '(b)  Corrected BV fraction', r'Current fraction $\rho_+$')
        plot_series(b, 'rho')
        b.set_ylim(0, 0.72)

        # Panel (c): Linear-response diffusion resistance
        style_axes(c, '(c)  Diffusion resistance', r'$r_{D,0}$ / $\Omega\,$cm$^2$')
        plot_series(c, 'rD0_ohmcm2')
        c.set_ylim(0, 52)

        f.legend(
            *b.get_legend_handles_labels(),
            loc='lower center',
            bbox_to_anchor=(0.64, 0.01),
            ncol=3,
            frameon=True,
            edgecolor='#cfd8de',
            facecolor='white',
            fontsize=9.2,
            columnspacing=1.5,
        )
        save(f, 1)


def fig2():
    """High-resolution 1x3 contour map of |err_D| (%) in Archive_v2 style with colorbar."""
    with plt.rc_context({
        'axes.spines.right': True,
        'axes.spines.top': True,
        'xtick.direction': 'in',
        'ytick.direction': 'in',
        'xtick.top': True,
        'ytick.right': True,
        'axes.titleweight': 'normal',
        'axes.titlesize': 10.5,
    }):
        f, aa = plt.subplots(1, 3, figsize=(12.6, 3.85), sharex=True, sharey=True)
        f.subplots_adjust(wspace=0.08, top=0.80, bottom=0.15, left=0.06, right=0.88)

        levels = [0, 1, 2, 5, 10, 20, 35, 50]
        cmap = plt.cm.inferno_r

        for k, s in enumerate(systems):
            a = aa[k]
            z = g[g.system == s].pivot(index='fraction', columns='T_C', values='err_pct').abs()
            T_vals = z.columns.to_numpy()
            F_vals = z.index.to_numpy()
            Z_vals = z.to_numpy()

            cf = a.contourf(
                T_vals,
                F_vals,
                np.clip(Z_vals, 0, 50),
                levels=levels,
                cmap=cmap,
                extend='max',
            )
            a.contour(T_vals, F_vals, Z_vals, levels=[2.0], colors=['#00e5ff'], linewidths=1.5, linestyles='-')
            a.contour(T_vals, F_vals, Z_vals, levels=[5.0], colors=['#00ff66'], linewidths=1.5, linestyles='--')
            a.set(
                xlim=(-10, 50),
                ylim=(0.005, 0.60),
                xticks=[-10, 0, 10, 20, 30, 40, 50],
                yticks=np.arange(0.1, 0.61, 0.1),
            )
            a.set_title(labels[k])
            a.set_xlabel('Temperature / °C')
            if k == 0:
                a.set_ylabel(r'Normalized current $i / i_{\mathrm{lim}}(T)$')

        cax = f.add_axes([0.90, 0.15, 0.018, 0.65])
        cbar = f.colorbar(cf, cax=cax, extend='max')
        cbar.set_ticks([0, 5, 10, 20, 35, 50])
        cbar.set_ticklabels(['0%', '5%', '10%', '20%', '35%', '≥50%'])
        cbar.set_label(r'Absolute diffusion resistance error $|\epsilon_D|$')

        legend_handles = [
            Line2D([0], [0], color='#00e5ff', lw=1.6, ls='-', label=r'$|\epsilon_D| = 2\%$'),
            Line2D([0], [0], color='#00ff66', lw=1.6, ls='--', label=r'$|\epsilon_D| = 5\%$'),
        ]
        f.legend(
            handles=legend_handles,
            loc='upper center',
            ncol=2,
            frameon=True,
            bbox_to_anchor=(0.47, 0.99),
        )
        save(f, 2)


def fig3():
    """Single-panel 5% absolute diffusion resistance error threshold in mA cm^-2."""
    with plt.rc_context({
        'axes.spines.right': True,
        'axes.spines.top': True,
        'xtick.direction': 'in',
        'ytick.direction': 'in',
        'xtick.top': True,
        'ytick.right': True,
    }):
        f, a = plt.subplots(figsize=(6.0, 3.85))
        f.subplots_adjust(left=0.13, right=0.96, top=0.89, bottom=0.16)
        style_axes(
            a,
            r'5% diffusion resistance error threshold ($L_e = 500\,\mu\mathrm{m}$)',
            r'Current density / mA cm$^{-2}$',
        )
        plot_series(a, 'err_5pct_mAcm2')
        a.set_ylim(0, 24)
        a.set_yticks(range(0, 25, 4))
        a.legend(
            loc='upper left',
            frameon=True,
            edgecolor='#cfd8de',
            facecolor='white',
            fontsize=9.2,
        )
        save(f, 3)


if __name__ == '__main__':
    fig1()
    fig2()
    fig3()
