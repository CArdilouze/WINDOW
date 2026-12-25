"""Supplementary figures S1 to S7 with their captions, drawn from the text results.

Usage: figures_supplement.py    (after ANALYSE/analyser.sh)
Output: PLOTS/ARTICLE/figures_supplement.pdf, figureS<N>.png and .pdf, and the captions in LaTeX
        (ARTICLE/supplement_captions.tex, read by ARTICLE/supplement.tex)
"""
import re
import sys

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

sys.path[:0] = ['/home/tow/WINDOW/SCRIPTS/ARTICLE', '/home/tow/WINDOW/SCRIPTS/ARTICLE/FIGURES']
from article_tools import MODELS, RESULTS
import figures_article
from figures_article import COLOURS, GREY, INK, NAMES, PAGE_WIDTH, PLOTS, make_pdf, zero_line_and_grid

SEASONS = ('hiver', 'printemps')
CAPTIONS_TEX = '/home/tow/WINDOW/ARTICLE/supplement_captions.tex'
captions = {}
NAMES, COLOURS = {**NAMES, 'ammc': 'BoM'}, {**COLOURS, 'ammc': '#6a4ce2'}
NUMBER = r'([+-]?\d+\.\d+)'
VALUE_CI = rf'{NUMBER} \[{NUMBER} {NUMBER}\]'


# --- Reading the text results ------------------------------------------------
def find(path, pattern, after=None):
    """Numbers of the first match of `pattern`, searched after the first match of `after`."""
    with open(RESULTS + path) as f:
        text = f.read()
    if after:
        text = text[re.search(after, text).end():]
    return [float(x) for x in re.search(pattern, text).groups()]


def skill(label, region):
    """{season: (value, low, high)} from skill_profils.txt; region 'boite' or 'Eurasie'."""
    values = find('skill_profils.txt', rf'(?m)^{re.escape(label)} +n=.*?{region}: plat {VALUE_CI} print {VALUE_CI}')
    return {'hiver': values[:3], 'printemps': values[3:]}


def potential(model, region, season, period=''):
    """(actual, low, high), (potential, low, high)."""
    values = find(f'previsibilite_potentielle_{model}.txt',
                  rf'{"plateau" if season == "hiver" else "printemps"} +skill reel {VALUE_CI} \| potentiel {VALUE_CI}',
                  after=rf'== {model} {period}.* {region}\n')
    return values[:3], values[3:]


def link(model, season, suffix=''):
    return find(f'lien_siberie_boite_{model}{suffix}.txt', rf'Siberie prevue / boite observee .*?{season} {VALUE_CI}')


def advection(model, season, source, suffix=''):
    """Mean-wind advection at lags -3 to +3; source 'mod' or 'era' (ERA5 at the same dates)."""
    values = find(f'bilan_modeles_{model}_{season}{suffix}.txt',
                  rf'adv vent moyen +\| -3\.\.\+3 mod {VALUE_CI} era {VALUE_CI}')
    return values[:3] if source == 'mod' else values[3:]


def save(fig, number, caption):
    """Vector figure for the LaTeX supplement, then the usual PNG and PDF page."""
    captions[number] = caption
    fig.savefig(f'{PLOTS}figure{number}.pdf', facecolor='w', bbox_inches='tight')
    figures_article.save(fig, number, caption)


def write_captions():
    """One macro per figure, used as \\supplementcaption{S1}."""
    with open(CAPTIONS_TEX, 'w') as f:
        f.write('% Written by SCRIPTS/ARTICLE/FIGURES/figures_supplement.py: do not edit by hand.\n')
        for number, text in captions.items():
            text = re.sub(r'(\d) (%|m |hPa)', r'\1\\,\2', text)
            for old, new in (('%', r'\%'), ('°', r'\textdegree '), ('–', '--'), ('−', '$-$')):
                text = text.replace(old, new)
            f.write(rf'\expandafter\def\csname caption:{number}\endcsname{{{text}}}' + '\n')


# --- Drawing -----------------------------------------------------------------
def point(ax, x, values, colour, season, marker='o'):
    """Value, with its confidence interval if given; filled in winter, open in spring."""
    if len(values) == 3:
        ax.plot([x, x], values[1:], color=colour, lw=1.5, zorder=2)
    ax.plot(x, values[0], marker, ms=6, mfc=colour if season == 'hiver' else 'w', mec=colour, mew=1.5, zorder=3)


def new_figure(n_panels, height=4.6, sharey=True, ratios=None):
    fig, axes = plt.subplots(1, n_panels, figsize=(PAGE_WIDTH, height), sharey=sharey, squeeze=False,
                             gridspec_kw={'width_ratios': ratios})
    fig.subplots_adjust(left=.08, right=.97, top=.84, bottom=.36, wspace=.08 if sharey else .25)
    for ax in axes[0]:
        zero_line_and_grid(ax)
        ax.tick_params(axis='x', length=0, labelcolor=INK)
    return fig, axes[0]


def legend(fig, models=(), markers=(), seasons=True):
    """Colours for the systems, shapes for the variants, filled or open for the season."""
    entry = lambda label, colour, marker, face: Line2D([], [], color=colour, lw=0, marker=marker, ms=6, mfc=face,
                                                       mew=1.5, label=label)
    handles = [entry(NAMES[m], COLOURS[m], 's', COLOURS[m]) for m in models]
    handles += [entry(label, GREY, marker, GREY) for marker, label in markers]
    if seasons:
        handles += [entry('winter', GREY, 'o', GREY), entry('spring', GREY, 'o', 'w')]
    fig.legend(handles=handles, loc='upper center', ncol=len(handles), frameon=False, fontsize=7.5,
               columnspacing=1.2, handletextpad=.3)


def compare(ax, models, variants, width=.11):
    """One group per system: winter then spring, and for each season the variants side by side.

    `variants` is a list of (marker, function(model, season) -> values or None).
    """
    for k, model in enumerate(models):
        for i, season in enumerate(SEASONS):
            for v, (marker, function) in enumerate(variants):
                values = function(model, season)
                if values is not None:
                    x = k + (i - .5) * .42 + (v - (len(variants) - 1) / 2) * width
                    point(ax, x, values, COLOURS[model], season, marker)
    ax.set(xticks=range(len(models)), xticklabels=[NAMES[m] for m in models], xlim=(-.5, len(models) - .5))


REGIONS = (('Eurasie', 'Extratropical Asia'), ('boite', 'East Asia'))


def figure_s1():
    fig, axes = new_figure(3, sharey=False)
    common = '_2005-2020'
    compare(axes[0], MODELS, [('o', lambda m, s: potential(m, 'boite', s, '2005-2020')[0]),
                              ('D', lambda m, s: potential(m, 'boite', s)[0])])
    compare(axes[1], MODELS, [('o', lambda m, s: advection(m, s, 'mod', common)),
                              ('D', lambda m, s: advection(m, s, 'mod'))])
    compare(axes[2], MODELS, [('o', lambda m, s: link(m, s, common)), ('D', lambda m, s: link(m, s))])
    axes[0].set(ylim=(-.45, 1), ylabel='Correlation')
    axes[1].set(ylim=(-.05, .5), ylabel='K day$^{-1}$ per s.d.')
    axes[2].set(ylim=(-.45, 1), ylabel='Correlation')
    for ax, title in zip(axes, ('(a) Skill, East Asia', '(b) Mean-wind advection',
                                '(c) Forecast Siberia →\nobserved East Asia')):
        ax.set_title(title)
    legend(fig, markers=(('o', 'common period 2005–2020'), ('D', 'full period')))
    gap = {m: (advection(m, 'hiver', 'mod', common)[0], advection(m, 'hiver', 'era', common)[0]) for m in MODELS}
    save(fig, 'S1', (
        'Main results on the common period 2005–2020 (16 years; circles) and on the full period of each system '
        '(diamonds), in winter (filled) and spring (open). (a) Weeks 3+4 skill over mid-latitude East Asia (mean of 10 '
        'members, as in Fig. 2). (b) Warming of East Asia by the mean wind around a western Siberian warm anomaly '
        '(as in Fig. 5). ERA5 at the same start dates gives, on the common period in winter, '
        + ', '.join(f'{gap[m][1]:.2f} against {gap[m][0]:.2f} for {NAMES[m]}' for m in MODELS)
        + ' (K per day). (c) Correlation between forecast western Siberia at days 12–18 and observed East Asia at '
        'days 19–31 (as in Fig. 6). Vertical lines: 95 % confidence interval (bootstrap over years).'))


def figure_s2():
    fig, axes = new_figure(2)
    for ax, letter, (region, title) in zip(axes, 'ab', REGIONS):
        compare(ax, MODELS, [('o', lambda m, s: skill(f'{m}_v2025', region)[s]),
                             ('D', lambda m, s: skill(f'{m}_v2025 brut', region)[s])])
        ax.set(ylim=(-.3, 1), title=f'({letter}) {title}')
    axes[0].set_ylabel('Anomaly correlation (weeks 3+4)')
    legend(fig, markers=(('o', 'linear trend removed'), ('D', 'trend kept')))
    save(fig, 'S2', (
        'Effect of the linear trend on weeks 3+4 skill, in winter (filled) and spring (open), for (a) extratropical Asia '
        'and (b) mid-latitude East Asia. Circles: trend removed, as in the main text; diamonds: trend kept. Keeping the trend '
        'raises the correlations, and the drop from winter to spring then disappears for HMCR over East Asia. '
        'Vertical lines: 95 % confidence interval (bootstrap over years).'))


def figure_s3():
    fig, axes = new_figure(2)
    models = MODELS + ('ammc',)
    for ax, letter, (region, title) in zip(axes, 'ab', REGIONS):
        compare(ax, models, [('D', lambda m, s: skill(m, region)[s]),
                             ('o', lambda m, s: None if m == 'ammc' else skill(f'{m}_v2025', region)[s])])
        ax.set(ylim=(-.5, 1), title=f'({letter}) {title}')
    axes[0].set_ylabel('Anomaly correlation (weeks 3+4)')
    legend(fig, markers=(('D', 'former version, 1996–2013'), ('o', '2025 version, full period')))
    save(fig, 'S3', (
        'Weeks 3+4 skill of the former versions (1996–2013; diamonds) and of the 2025 versions (full period of each '
        'system; circles), in winter (filled) and spring (open), for (a) extratropical Asia and (b) mid-latitude East Asia. BoM '
        'is only available in its former version. Periods differ, so the gaps mix the effects of the version and of the '
        'years. Vertical lines: 95 % confidence interval (bootstrap over years).'))


def figure_s4():
    continents = (('Eurasie', 'Extratropical\nAsia'), ('Europe', 'Europe'), ('Am.Nord', 'North\nAmerica'))
    fig, axes = new_figure(3)
    for ax, letter, model in zip(axes, 'abc', MODELS):
        for k, (name, _) in enumerate(continents):
            for i, season in enumerate(SEASONS):
                values = find(f'continents_{model}.txt', rf' {re.escape(name)} moyenne {VALUE_CI}', after=f' {season}\n')
                point(ax, k + (i - .5) * .3, values, COLOURS[model], season)
        ax.set(xticks=range(3), xticklabels=[c[1] for c in continents], xlim=(-.5, 2.5), ylim=(-.3, 1),
               title=f'({letter}) {NAMES[model]}')
    axes[0].set_ylabel('Anomaly correlation (weeks 3+4)')
    legend(fig)
    save(fig, 'S4', (
        'Weeks 3+4 skill of the mean 2 m temperature over land in extratropical Asia (35–70°N, 40–146°E), Europe '
        '(36–70°N, 10°W–40°E) and North America (30–70°N, 168–55°W), in winter (filled) and spring (open). In winter, '
        'extratropical Asia does not differ significantly from Europe in any system. In spring, skill vanishes over '
        'Europe but not over North America. Vertical lines: 95 % confidence interval (bootstrap over years).'))


def figure_s5():
    fig, axes = new_figure(2)
    changes = {}
    for ax, letter, (region, title) in zip(axes, 'ab', REGIONS):
        for k, model in enumerate(MODELS):
            before, after, low, high = find(
                'mode_initial.txt',
                rf'{model} {region}: r obs \S+ previ \S+ skill {NUMBER} -> {NUMBER} d\[{NUMBER} {NUMBER}\]',
                after=r'== hiver, mode 1 de t2m J-7\.\.J-1')
            changes[region, model] = f'{NAMES[model]} [{low:+.2f}, {high:+.2f}]'.replace('-', '−')
            ax.plot([k - .12, k + .12], [before, after], color=COLOURS[model], lw=1.5, zorder=2)
            point(ax, k - .12, [before], COLOURS[model], 'hiver', 'o')
            point(ax, k + .12, [after], COLOURS[model], 'hiver', 'D')
            for x, value, side in ((k - .12, before, 'right'), (k + .12, after, 'left')):
                ax.text(x + (-.09 if side == 'right' else .09), value, f'{value:.2f}', ha=side, va='center', size=7.5)
        ax.set(xticks=range(3), xticklabels=[NAMES[m] for m in MODELS], xlim=(-.55, 2.55), ylim=(-.05, .8),
               title=f'({letter}) {title}')
    axes[0].set_ylabel('Anomaly correlation (weeks 3+4)')
    legend(fig, markers=(('o', 'all signal'), ('D', 'initial mode removed')), seasons=False)
    save(fig, 'S5', (
        'Share of the winter skill linked to the initial state. Weeks 3+4 skill before (circles) and after (diamonds) '
        'removing the leading mode that links observed 2 m temperature in the week before the start to extratropical Asian '
        'temperature at weeks 3+4 (maximum covariance analysis, ERA5 1980–2024). This mode combines a positive Arctic '
        'Oscillation and an already warm Eurasia. 95 % confidence interval of the change, (a) extratropical Asia: '
        + ', '.join(changes['Eurasie', m] for m in MODELS) + '; (b) mid-latitude East Asia: '
        + ', '.join(changes['boite', m] for m in MODELS) + '.'))


def figure_s6():
    fig, axes = new_figure(2)
    for ax, letter, (region, title) in zip(axes, 'ab', REGIONS):
        compare(ax, MODELS, [('o', lambda m, s: potential(m, region, s)[0]),
                             ('D', lambda m, s: potential(m, region, s)[1])])
        ax.set(ylim=(-.3, 1), title=f'({letter}) {title}')
    axes[0].set_ylabel('Correlation')
    legend(fig, markers=(('o', 'actual skill'), ('D', 'potential predictability')))
    save(fig, 'S6', (
        'Actual skill (circles) and potential predictability (diamonds) at weeks 3+4 in winter (filled) and spring '
        '(open), for (a) extratropical Asia and (b) mid-latitude East Asia. Each member is withheld in turn: the mean of the other '
        '10 is compared with ERA5 (actual) or with the withheld member (potential). Over East Asia in spring, '
        'actual skill is significantly below potential predictability in the three systems. Vertical lines: 95 % '
        'confidence interval (bootstrap over years).'))


def figure_s7():
    fig, axes = new_figure(2, ratios=(1, 1))

    def circulation(model, season):
        """Siberia -> 500 hPa height over East Asia: observed (with interval) and members."""
        values = find(f'circulation_boite_{model}.txt',
                      rf'Siberie -> z500 boite: obs {VALUE_CI} \| membres {NUMBER}', after=rf' {season}\n')
        return values[:3], values[3:]

    def snow(model, season):
        """Snow cover at days 12-18 -> t2m at days 19-31: members, satellite observations."""
        values = find(f'neige_boite_{model}.txt',
                      rf'neige prec +-> t2m cible : membres {VALUE_CI} .*?\| CDR {VALUE_CI}', after=rf'-- {season}\n')
        return values[3:], values[:3]

    def corrected(model):
        before, after = find(f'circulation_boite_{model}.txt', rf'skill boite brut {NUMBER} \| .*? corrigee {NUMBER}',
                             after=' printemps\n')
        return f'{NAMES[model]} {before:.2f} to {after:.2f}'

    compare(axes[0], MODELS, [('D', lambda m, s: circulation(m, s)[0]), ('o', lambda m, s: circulation(m, s)[1])])
    compare(axes[1], MODELS, [('D', lambda m, s: snow(m, s)[0]),
                              ('o', lambda m, s: None if m == 'rums' else snow(m, s)[1])])
    axes[0].set(ylim=(-.7, .6), ylabel='Correlation')
    axes[0].set_title('(a) Western Siberia → 500 hPa height\nover East Asia')
    axes[1].set_title('(b) Snow cover → 2 m temperature,\nEast Asia')
    legend(fig, markers=(('D', 'observed'), ('o', 'individual members')))
    save(fig, 'S7', (
        'Two candidate explanations of the low spring skill over mid-latitude East Asia, in observations (diamonds; at the start '
        'dates and years of each system) and in individual members (circles), in winter (filled) and spring (open). (a) '
        'Correlation between western Siberian 2 m temperature at days 12–18 and 500 hPa height over East Asia at '
        'days 19–31. In spring, the systems miss the observed downstream trough (negative correlation), but correcting '
        'this link in the forecasts does not raise the skill (' + ', '.join(corrected(m) for m in MODELS) + '). '
        '(b) Correlation between snow cover at days 12–18 and 2 m temperature at days 19–31 over East Asia; '
        'observed snow cover from the NOAA/Rutgers record. In spring, the observed link is significant over the ECMWF '
        'and CNRM years only, and the members of both systems reproduce it. The members of HMCR are not shown because '
        'its snow is unreliable. Vertical lines: 95 % confidence interval (bootstrap over years), not '
        'available for the members in (a).'))


if __name__ == '__main__':
    make_pdf('figures_supplement.pdf',
             (figure_s1, figure_s2, figure_s3, figure_s4, figure_s5, figure_s6, figure_s7))
    write_captions()
