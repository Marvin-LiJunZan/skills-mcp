"""Compact paired-bar panels: muted gold/steel blue, narrow bars, small multiples.

Use for two categorical observations per metric. Pass source values unchanged;
percentages/error bars/sample sizes are never inferred from styling.
"""
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator

PAIRED_COLORS = ('#F3C172', '#7FA5CD')

def paired_bar_panels(panels, labels, *, ncols=None, figsize=None, fontsize=13,
                      bar_width=.52, xlim=(-.65, 1.65)):
    """panels: dicts with `values` (two), `caption`, `ylabel`, optional ylim/format.

    Default is a compact horizontal strip. For narrow layouts set ncols=2.
    At 140–160 mm final width, use short or wrapped category labels.
    """
    if len(labels) != 2:raise ValueError('Exactly two category labels are required')
    if not 0 < bar_width < .7:raise ValueError('Use a narrow bar_width below 0.7')
    ncols=ncols or len(panels);rows=(len(panels)+ncols-1)//ncols
    fig,axes=plt.subplots(rows,ncols,figsize=figsize or(2.7*ncols,3.25*rows),squeeze=False,layout='constrained')
    for ax,panel in zip(axes.flat,panels):
        values=np.asarray(panel['values'],dtype=float)
        if values.shape!=(2,) or not np.all(np.isfinite(values)):raise ValueError('Each panel needs two finite source values')
        if np.any(values<0):raise ValueError('This zero-baseline template expects nonnegative quantities')
        top=panel.get('ylim',(0,float(max(values)*1.3 or 1)))[1]
        if top <= max(values):raise ValueError('Upper limit must leave room for value labels')
        ax.bar([0,1],values,width=bar_width,color=PAIRED_COLORS,edgecolor='#494949',linewidth=.8,zorder=3)
        ax.set_xlim(*xlim);ax.set_ylim(0,top);ax.set_box_aspect(.92)
        ax.set_xticks([0,1],labels,fontsize=fontsize)
        ax.set_ylabel(panel['ylabel'],fontsize=fontsize,labelpad=3)
        ax.yaxis.set_major_locator(MaxNLocator(nbins=4,integer=panel.get('integer_ticks',True)))
        ax.tick_params(axis='both',direction='in',top=False,right=False,length=3,width=.8,labelsize=fontsize)
        ax.set_axisbelow(True);ax.grid(axis='y',color='#DDDDDD',linestyle='--',linewidth=.45,alpha=.8)
        for spine in ax.spines.values():spine.set_visible(True);spine.set_color('#222222');spine.set_linewidth(.8)
        fmt=panel.get('format','g')
        for x,v in enumerate(values):ax.text(x,v+top*.018,format(v,fmt),ha='center',va='bottom',fontsize=fontsize+1)
        ax.text(.5,-.37,panel['caption'],transform=ax.transAxes,ha='center',va='top',fontsize=fontsize)
    for ax in list(axes.flat)[len(panels):]:ax.set_visible(False)
    return fig,axes
