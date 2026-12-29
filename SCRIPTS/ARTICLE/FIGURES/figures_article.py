"""The six article figures with their captions: one PDF (one page each), and one PDF and one PNG per figure.

Usage: figures_article.py    (after donnees_figures.sh and ANALYSE/analyser.sh)
Output: PLOTS/ARTICLE/figures_article.pdf, figure<N>.pdf (used by article.tex) and figure<N>.png
"""
import os
import re
import sys
import textwrap

import matplotlib
matplotlib.use('Agg')
import cartopy.crs as ccrs
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.colors import BoundaryNorm, LinearSegmentedColormap
from matplotlib.lines import Line2D

sys.path.insert(0, '/home/tow/WINDOW/SCRIPTS/ARTICLE')
from article_tools import DATA, EURASIA, MAX_OROGRAPHY, MODELS, NE_ASIA, PLOTS, RESULTS, W_SIBERIA

# --- Style -------------------------------------------------------------------
NAMES = {'era': 'ERA5', 'ecmf': 'ECMWF', 'lfpw': 'CNRM', 'rums': 'HMCR'}
COLOURS = {'era': '#191919', 'ecmf': '#257de0', 'lfpw': '#f47230', 'rums': '#00b894'}   # colour-blind safe
SEASON_NAMES = {'hiver': 'Winter', 'printemps': 'Spring'}
INK, GREY, AXIS, GRID = '#191919', '#666666', '#9c9c9c', '#ececec'
DIVERGING = LinearSegmentedColormap.from_list(
    'diverging', ['#0e3d7e', '#257de0', '#9dc8f7', '#efefef', '#f6b3b0', '#dc3c3d', '#7d1518'])
DASHED = (0, (3, 1.5))
EURASIA_COLOUR = '#6a4ce2'
PAGE_WIDTH = 8.27                               # inches (A4)
LATLON = ccrs.PlateCarree()
MAP = ccrs.PlateCarree(central_longitude=100)
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 8, 'axes.edgecolor': AXIS, 'axes.linewidth': .6,
                     'axes.spines.top': False, 'axes.spines.right': False, 'xtick.color': GREY, 'ytick.color': GREY,
                     'axes.labelcolor': INK, 'axes.titlesize': 8.5, 'axes.titlelocation': 'left', 'pdf.fonttype': 42})


# --- Helpers -----------------------------------------------------------------
def draw_box(ax, box, style='-', colour=INK):
    lat0, lat1, lon0, lon1 = box
    ax.plot([lon0, lon1, lon1, lon0, lon0], [lat0, lat0, lat1, lat1, lat0], color=colour, lw=1.3, ls=style,
            transform=LATLON, zorder=5)


def decorate_map(ax, extent, left_labels, bottom_labels):
    """Coastlines, grid, and the two study regions (solid: East Asia, dashed: western Siberia)."""
    ax.set_extent(extent, LATLON)
    ax.coastlines(lw=.4, color='#555555')
    ax.spines['geo'].set(lw=.5, color=AXIS)
    grid = ax.gridlines(draw_labels=True, lw=.3, color='#cccccc', xlocs=range(-180, 181, 30), ylocs=range(20, 81, 20))
    grid.top_labels = grid.right_labels = False
    grid.left_labels, grid.bottom_labels = left_labels, bottom_labels
    grid.xlabel_style = grid.ylabel_style = {'size': 6.5, 'color': GREY}
    draw_box(ax, NE_ASIA)
    draw_box(ax, W_SIBERIA, DASHED)


def horizontal_colourbar(fig, mappable, position, label, **options):
    bar = fig.colorbar(mappable, cax=fig.add_axes(position), orientation='horizontal', **options)
    bar.outline.set_visible(False)
    bar.set_label(label, size=7.5)


def zero_line_and_grid(ax):
    ax.axhline(0, color=AXIS, lw=.8)
    ax.grid(axis='y', color=GRID, lw=.5)
    ax.set_axisbelow(True)


def save(fig, number, caption):
    """Vector figure for LaTeX and PNG, without caption, then PDF page with the caption at the bottom."""
    fig.savefig(f'{PLOTS}figure{number}.pdf', dpi=300, facecolor='w', bbox_inches='tight')
    fig.savefig(f'{PLOTS}figure{number}.png', dpi=200, facecolor='w', bbox_inches='tight')
    lines = textwrap.wrap(f'Figure {number}. {caption}', int(fig.get_size_inches()[0] * 14.6), break_on_hyphens=False)
    fig.text(.06, .015, '\n'.join(lines), fontsize=8, va='bottom', ha='left', linespacing=1.35, color=INK)
    pdf.savefig(fig, facecolor='w')
    plt.close(fig)


# --- Figure 1 ----------------------------------------------------------------
def figure1():
    z = np.load(DATA + 'fig1.npz')
    levels = np.arange(-.8, .81, .1)
    lon2d, lat2d = np.meshgrid(z['lon'], z['lat'])
    fig = plt.figure(figsize=(PAGE_WIDTH, 6.9))
    grid = fig.add_gridspec(3, 2, left=.07, right=.97, top=.93, bottom=.26, hspace=.02, wspace=.06)
    for i, model in enumerate(MODELS):
        for j, season in enumerate(SEASON_NAMES):
            ax = fig.add_subplot(grid[i, j], projection=MAP)
            acc = np.where(z['terre'], z[f'{model}_{season}'], np.nan)
            low, high = z[f'{model}_{season}_ic']
            significant = ((low > 0) | (high < 0)) & z['terre']
            mesh = ax.pcolormesh(z['lon'], z['lat'], acc, cmap=DIVERGING, norm=BoundaryNorm(levels, 256),
                                 transform=LATLON, rasterized=True)
            ax.scatter(lon2d[significant], lat2d[significant], s=1.2, c=INK, lw=0, transform=LATLON)
            draw_box(ax, EURASIA, colour=EURASIA_COLOUR)
            decorate_map(ax, (0, 180, 21, 78), left_labels=j == 0, bottom_labels=i == 2)
            ax.set_title(f'({"abcdef"[2 * i + j]}) {NAMES[model]}, {SEASON_NAMES[season].lower()}')
    fig.legend(handles=[Line2D([], [], color=EURASIA_COLOUR, lw=1.3, label='Extratropical Asia'),
                        Line2D([], [], color=INK, lw=1.3, ls=DASHED, label='Western Siberia'),
                        Line2D([], [], color=INK, lw=1.3, label='East Asia')],
               loc='upper center', ncol=3, frameon=False, fontsize=8)
    horizontal_colourbar(fig, mesh, [.3, .215, .42, .014], 'Anomaly correlation (weeks 3+4)',
                         ticks=np.arange(-.8, .81, .4))
    save(fig, 1, (
        'Skill of 2 m temperature re-forecasts at weeks 3+4 (days 19–32) over land. Anomaly correlation between the '
        '11-member ensemble mean and ERA5 for forecasts started in winter (10 January–10 March; a, c, e) and spring '
        '(1 April–20 May; b, d, f), for ECMWF (2005–2024), CNRM (1999–2024) and HMCR (1991–2020), on 3° grid cells. '
        'Linear trends are removed. Dots: 95 % confidence interval (bootstrap over years) excludes zero, without '
        'correction for multiple testing. Boxes: regions averaged in the '
        'following figures, extratropical Asia (35–70°N, 40–146°E; purple), western Siberia (50–65°N, 60–100°E, including '
        'northern Kazakhstan; dashed) and mid-latitude East Asia (35–58°N, 105–146°E; solid black).'))


# --- Figure 2 ----------------------------------------------------------------
def day_of_year(md):
    return np.array([(np.datetime64(f'2001-{x[:2]}-{x[2:]}') - np.datetime64('2001-01-01')).astype(int) for x in md])


def figure2():
    z = np.load(DATA + 'fig2.npz')
    fig, axes = plt.subplots(2, 3, figsize=(PAGE_WIDTH, 6.6), sharey=True, sharex=True)
    fig.subplots_adjust(left=.08, right=.97, top=.9, bottom=.27, hspace=.2, wspace=.08)
    for j, model in enumerate(MODELS):
        x = day_of_year(z[f'{model}_md'])
        for i, (region, title) in enumerate((('Eurasie', 'extratropical Asia'), ('boite', 'East Asia'))):
            ax = axes[i, j]
            skill, low, high, potential = z[f'{model}_{region}'].T[:4]
            zero_line_and_grid(ax)
            for limits in (('0110', '0310'), ('0401', '0520')):
                ax.axvspan(*day_of_year(limits), color='#f2f2f2', lw=0, zorder=0)
            ax.fill_between(x, low, high, color=COLOURS[model], alpha=.2, lw=0)
            ax.plot(x, skill, color=COLOURS[model], lw=2)
            ax.plot(x, potential, color=INK, lw=1.4, ls=(0, (4, 2)))
            ax.set(ylim=(-.45, 1), xlim=(3, 143), xticks=day_of_year(['0101', '0201', '0301', '0401', '0501']),
                   xticklabels=['Jan', 'Feb', 'Mar', 'Apr', 'May'])
            ax.set_title(f'({"abcdef"[3 * i + j]}) {NAMES[model]}, {title}')
            if i == 0:
                ax.text(37, .93, 'winter', ha='center', size=7, color=GREY)
                ax.text(114, .93, 'spring', ha='center', size=7, color=GREY)
            else:
                ax.set_xlabel('Forecast start date')
            if j == 0:
                ax.set_ylabel('Correlation')
    handles = [Line2D([], [], color=COLOURS[m], lw=2, label=f'{NAMES[m]} skill') for m in MODELS]
    handles.append(Line2D([], [], color=INK, lw=1.4, ls=(0, (4, 2)), label='Potential predictability'))
    fig.legend(handles=handles, loc='upper center', ncol=4, frameon=False, fontsize=8)
    save(fig, 2, (
        'Actual skill and potential predictability of regional-mean 2 m temperature at weeks 3+4, from January to '
        'May, for extratropical Asia (a–c) and mid-latitude East Asia (d–f), averaged over all grid points (land and sea) of the boxes '
        'shown in Fig. 1. Coloured lines: correlation of the mean '
        'of 10 members with ERA5, with 95 % confidence interval (shading, bootstrap over years). Dashed lines: '
        'correlation of the same mean with the withheld member, averaged over the 11 members. Each value pools three '
        'consecutive start dates, so neighbouring values are not independent. Grey bands: start dates used as winter '
        'and spring. Over East Asia in spring, potential predictability clearly exceeds actual skill, which '
        'suggests overconfident forecasts.'))


# --- Figure 3 ----------------------------------------------------------------
def figure3():
    z = np.load(DATA + 'fig3.npz')
    levels = np.arange(-.6, .61, .1)
    lon2d, lat2d = np.meshgrid(z['lon'], z['lat'])
    fig = plt.figure(figsize=(PAGE_WIDTH, 4.1))
    grid = fig.add_gridspec(1, 2, left=.07, right=.97, top=.93, bottom=.5, wspace=.06)
    for j, season in enumerate(SEASON_NAMES):
        ax = fig.add_subplot(grid[0, j], projection=MAP)
        low, high = z[season + '_ic']
        significant = (low > 0) | (high < 0)
        mesh = ax.pcolormesh(z['lon'], z['lat'], z[season], cmap=DIVERGING, norm=BoundaryNorm(levels, 256),
                             transform=LATLON, rasterized=True)
        ax.scatter(lon2d[significant], lat2d[significant], s=1.2, c=INK, lw=0, transform=LATLON)
        decorate_map(ax, (0, 180, 21, 78), left_labels=j == 0, bottom_labels=True)
        ax.set_title(f'({"ab"[j]}) {SEASON_NAMES[season]}')
    horizontal_colourbar(fig, mesh, [.3, .43, .42, .022], 'Correlation with East Asia at days 19–32',
                         ticks=np.arange(-.6, .61, .3))

    def text(season, region):
        value, low, high = z[f'{season}_{region}']
        return f'{value:.2f} [{low:.2f}, {high:.2f}]'.replace('-', '−')

    save(fig, 3, (
        'Observed precursors of mid-latitude East Asian temperature (ERA5, 1980–2024). Correlation between 2 m temperature '
        'at each grid cell at days 12–18 and the mean over East Asia (solid box) at days 19–32, for all '
        'start dates in (a) winter and (b) spring. Dots: 95 % confidence interval (bootstrap over years) excludes zero, without '
        'correction for multiple testing. The western Siberian box (dashed) was chosen from maps of this kind; its '
        'mean gives a correlation of ' + text('hiver', 'SibOcc') + ' in winter and ' + text('printemps', 'SibOcc')
        + ' in spring, against ' + text('hiver', 'boite') + ' and ' + text('printemps', 'boite') + ' for East '
        'Asia itself at days 12–18. Given the latter, the partial correlation of western Siberia is '
        + text('hiver', 'partiel') + ' in winter.'))


# --- Figure 4 ----------------------------------------------------------------
def figure4():
    z = np.load(DATA + 'fig4.npz')
    levels = np.arange(-3, 3.01, .5)
    lon, lat, lags = z['lon'], z['lat'], z['lag']
    lon2d, lat2d = np.meshgrid(lon, lat)
    thin = np.s_[1::4, 1::5]                    # one wind arrow every 6 x 7.5 degrees
    fig = plt.figure(figsize=(PAGE_WIDTH, 8.9))
    grid = fig.add_gridspec(3, 2, left=.08, right=.97, top=.96, bottom=.3, hspace=.3, wspace=.1,
                            height_ratios=(1.35, 1, 1))
    for j, season in enumerate(SEASON_NAMES):
        # Longitude-lag section
        ax = fig.add_subplot(grid[0, j])
        filled = ax.contourf(lon, lags, z[season + '_H'], levels, cmap=DIVERGING, extend='both')
        low, high = z[season + '_Hic']
        significant = (low > 0) | (high < 0)
        dot_lag, dot_lon = np.where(significant[::2, ::2])
        ax.scatter(lon[::2][dot_lon], lags[::2][dot_lag], s=1.2, color=INK, lw=0)
        ax.axhline(0, color=GREY, lw=.6)
        for box, label, style in ((W_SIBERIA, 'W Siberia', DASHED), (NE_ASIA, 'East Asia', '-')):
            for edge in box[2:]:
                ax.axvline(edge, color=INK, lw=1, ls=style)
            ax.text((box[2] + box[3]) / 2, 18.2, label, ha='center', size=7.5, zorder=6,
                    bbox=dict(fc='w', ec='none', pad=1.5))
        ticks = range(60, 161, 20)
        ax.set(xlim=(45, 160), ylim=(-10, 20), xticks=ticks, xticklabels=[f'{v}°E' for v in ticks])
        ax.set_title(f'({"ab"[j]}) {SEASON_NAMES[season]}: 40–60°N mean')
        if j == 0:
            ax.set_ylabel('Lag (days)')
        else:
            ax.set_yticklabels([])

        # Maps with the mean wind
        u, v = (np.where(z['z'] > MAX_OROGRAPHY, np.nan, z[f'{season}_{n}'])[thin] for n in 'uv')
        for i, window in enumerate(('days −3 to +3', 'days +4 to +10')):
            ax = fig.add_subplot(grid[1 + i, j], projection=MAP)
            ax.contourf(lon, lat, z[season + '_T'][i], levels, cmap=DIVERGING, extend='both', transform=LATLON)
            arrows = ax.quiver(lon2d[thin], lat2d[thin], u, v, transform=LATLON, scale=190, width=.0032, color=INK,
                               zorder=4)
            decorate_map(ax, (42, 160, 32, 71), left_labels=j == 0, bottom_labels=i == 1)
            ax.set_title(f'({"cdef"[2 * i + j]}) {SEASON_NAMES[season]}: {window}')
            if i == 1 and j == 1:
                ax.quiverkey(arrows, .93, -.27, 10, '10 m s$^{-1}$', labelpos='W', coordinates='axes',
                             fontproperties={'size': 7})
    horizontal_colourbar(fig, filled, [.26, .235, .42, .012],
                         '850 hPa temperature anomaly (K per s.d. of the western Siberian index)')
    save(fig, 4, (
        'Eastward progression of the western Siberian temperature anomaly in ERA5 (1979–2024). Daily 850 hPa '
        'temperature anomalies are regressed on the standardised 7-day mean 2 m temperature of western Siberia, '
        'centred on lag 0, for index dates from 24 January to 24 March (winter) and 15 April to 3 June (spring). '
        '(a, b) Mean over 40–60°N as a function of longitude and lag; dots: 95 % confidence interval (bootstrap over '
        'years) excludes zero; solid and dashed vertical lines: longitudes of mid-latitude East Asia and western Siberia. '
        '(c–f) Maps averaged over two lag windows, with the climatological 850 hPa wind (arrows, not shown above '
        '1300 m). One standard deviation of the index is computed separately for each season.'))


# --- Figure 5 ----------------------------------------------------------------
def read_budget(source, season, matched=False):
    """{term: (value, low, high)} for lags -3 to +3, from the text output of the budget scripts.

    matched=True: ERA5 at the start dates and years of the system `source`.
    """
    if source == 'era':
        path, start = f'{RESULTS}bilan_era5_{season}.txt', r'-3\.\.\+3: '
    else:
        path, start = f'{RESULTS}bilan_modeles_{source}_{season}.txt', r'-3\.\.\+3 mod '
        if matched:
            start = r'-3\.\.\+3 mod [^|]*?era '
    number = r'([+-][\d.]+)'
    terms = {}
    with open(path) as f:
        for line in f:
            if 'autour d une boite' in line:    # second table of the ERA5 file: other index
                break
            name = re.match(r"\s+(T'|[a-z][a-z .']+?)\s+(?:\| )?(-10|-3)\.\.", line)
            values = re.search(start + rf'{number} \[{number} {number}\]', line)
            if name and values:
                terms[name[1].strip()] = tuple(map(float, values.groups()))
    return terms


def figure5():
    # Term names in the ERA5 and model files, and label
    terms = (('adv vent moyen', 'adv vent moyen', 'Mean wind ×\nT anomaly'),
             ('adv vent anormal', 'vent anormal', 'Anomalous wind ×\nmean T gradient'),
             ('non lineaire', 'non lineaire', 'Non-linear'),
             ('tendance', 'tendance', 'Net\ntendency'))
    sources = ('era',) + MODELS
    fig, axes = plt.subplots(2, 1, figsize=(PAGE_WIDTH, 6.6), sharex=True, sharey=True)
    fig.subplots_adjust(left=.1, right=.97, top=.9, bottom=.27, hspace=.42)
    for i, season in enumerate(SEASON_NAMES):
        ax = axes[i]
        zero_line_and_grid(ax)
        for k, source in enumerate(sources):
            budget = read_budget(source, season)
            for t, (era5_name, model_name, _) in enumerate(terms):
                value, low, high = budget[era5_name if source == 'era' else model_name]
                x = t + (k - 1.5) * .18
                ax.bar(x, value, .155, color=COLOURS[source])
                ax.plot([x, x], [low, high], color=AXIS if source == 'era' else INK, lw=1.1)
                top = high
                if source != 'era':
                    matched = read_budget(source, season, matched=True)[model_name][0]
                    ax.plot(x, matched, 'D', ms=4.5, mfc='w', mec=INK, mew=1, zorder=4)
                    top = max(high, matched + .015)
                if t == 0:
                    ax.text(x, top + .02, f'{value:.2f}', ha='center', size=7.5)
        ax.set(ylim=(-.32, .56), xticks=range(len(terms)), xticklabels=[t[2] for t in terms])
        ax.tick_params(axis='x', length=0, labelbottom=True, labelcolor=INK)
        ax.set_ylabel('K day$^{-1}$ per s.d.')
        ax.set_title(f'({"ab"[i]}) {SEASON_NAMES[season]}')
    handles = [plt.Rectangle((0, 0), 1, 1, color=COLOURS[s], label=NAMES[s]) for s in sources]
    handles.append(Line2D([], [], color=INK, lw=0, marker='D', ms=4.5, mfc='w', label='ERA5 at the dates of the system'))
    fig.legend(handles=handles,
               loc='upper center', ncol=5, frameon=False, fontsize=8)
    save(fig, 5, (
        '850 hPa temperature budget over mid-latitude East Asia around the time of a western Siberian warm anomaly (lags −3 '
        'to +3 days), in ERA5 (1979–2024) and in the individual members of the three re-forecast systems, in (a) '
        'winter and (b) spring. Terms are regressed on the standardised western Siberian index, which is centred on '
        'forecast day 15 in the re-forecasts. Bars: regression coefficient; diamonds: ERA5 at the start dates '
        'and years of each system; vertical lines: 95 % confidence interval '
        '(bootstrap over years). Grid points above 1300 m are excluded. Vertical and residual terms are not shown, as '
        'they are available for ERA5 only (winter: 0.00 and −0.08 K per day). ERA5 uses daily means, the re-forecasts '
        '00 UTC fields.'))


# --- Figure 6 ----------------------------------------------------------------
def figure6():
    z = np.load(DATA + 'fig6.npz')
    fig, (left, right) = plt.subplots(1, 2, figsize=(PAGE_WIDTH, 6), sharey=True,
                                      gridspec_kw={'width_ratios': (1.45, 1)})
    fig.subplots_adjust(left=.08, right=.97, top=.86, bottom=.38, wspace=.08)

    def point(ax, x, values, model, season):
        """Value with its confidence interval; filled in winter, open in spring."""
        colour = COLOURS[model]
        ax.plot([x, x], values[1:], color=colour, lw=1.6, zorder=2)
        ax.plot(x, values[0], 'o', ms=6.5, mfc=colour if season == 'hiver' else 'w', mec=colour, mew=1.6, zorder=3)

    for ax in (left, right):
        zero_line_and_grid(ax)
        ax.tick_params(axis='x', length=0, labelcolor=INK)
    for i, season in enumerate(SEASON_NAMES):
        for k, model in enumerate(MODELS):
            for link in range(3):
                point(left, link + (i - .5) * .42 + (k - 1) * .11, z[f'{model}_{season}_liens'][link], model, season)
            for half in range(2):               # strong, weak
                point(right, i + (half - .5) * .46 + (k - 1) * .12, z[f'{model}_{season}_force'][half], model, season)
        right.text(i, -.41, SEASON_NAMES[season], ha='center', color=INK)
    left.set(xticks=range(3), ylim=(-.45, 1), ylabel='Correlation',
             xticklabels=['Observed Siberia →\nobserved East Asia', 'Forecast Siberia →\nforecast East Asia',
                          'Forecast Siberia →\nobserved East Asia'])
    left.set_title('(a) Link from western Siberia (days 12–18)\nto East Asia (days 19–32)')
    right.set(xticks=[-.23, .23, .77, 1.23], xticklabels=['strong', 'weak', 'strong', 'weak'])
    right.set_title('(b) Skill over East Asia, by strength of\nthe forecast Siberian anomaly')
    handles = [Line2D([], [], color=COLOURS[m], lw=1.6, marker='o', ms=6.5, label=NAMES[m]) for m in MODELS]
    handles += [Line2D([], [], color=GREY, lw=0, marker='o', ms=6.5, mfc=face, mew=1.6, label=label)
                for face, label in ((GREY, 'winter'), ('w', 'spring'))]
    fig.legend(handles=handles, loc='upper center', ncol=5, frameon=False, fontsize=8)

    differences = []
    for model in MODELS:
        value, low, high = z[f'{model}_hiver_force'][2]
        differences.append(f'{NAMES[model]} {value:+.2f} [{low:+.2f}, {high:+.2f}]'.replace('-', '−'))
    save(fig, 6, (
        'Western Siberia as a source of winter predictability for mid-latitude East Asia. (a) Correlation between 2 m '
        'temperature anomalies over western Siberia at days 12–18 and over East Asia at days 19–32: both '
        'observed (ERA5, at the start dates and years of each system), both forecast, and forecast Siberia against '
        'observed East Asia. The observed values differ between systems, mainly because the years differ. '
        '(b) Weeks 3+4 skill over East Asia when the forecast Siberian anomaly is '
        'strong or weak (above or below its median magnitude for each start date). Strong minus weak in winter: '
        + '; '.join(differences) + '; no significant difference in spring. A stronger forecast signal partly raises '
        'the correlation by construction. Forecasts are ensemble means, which raises forecast–forecast correlations. '
        'Vertical lines: 95 % confidence interval (bootstrap over years).'))


def make_pdf(name, figures):
    """Draw the figures, one page each. `save` writes to the global `pdf`."""
    global pdf
    os.makedirs(PLOTS, exist_ok=True)
    with PdfPages(PLOTS + name) as pdf:
        for figure in figures:
            figure()
    print('ok')


if __name__ == '__main__':
    make_pdf('figures_article.pdf', (figure1, figure2, figure3, figure4, figure5, figure6))
