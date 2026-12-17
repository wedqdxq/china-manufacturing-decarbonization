"""Produce new SI panels from independently audited point data; source plots remain untouched."""
from pathlib import Path
import json, math, textwrap, os, sys
ROOT=Path(__file__).resolve().parent
if (ROOT/'vendor').exists(): sys.path.insert(0,str(ROOT/'vendor'))
os.environ.setdefault('MPLCONFIGDIR',str(ROOT/'plot_cache'))
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from scipy.stats import spearmanr

df=pd.read_csv(ROOT/'plot_points.csv',encoding='utf-8-sig')
selected=['FFR','ETS','RE','ECF','TR','CP','GGC','BFS','TAX']
colors={'East':'#D55E00','Central':'#0072B2','West':'#009E73'}
markers={'East':'o','Central':'s','West':'^'}
plt.rcParams.update({'font.family':'Arial','font.size':7,'axes.linewidth':.65,'pdf.fonttype':42,'ps.fonttype':42})
statistics={}

def panel(ax, tool, letter):
    all_rows=df[df.tool==tool]; frame=all_rows.dropna(subset=['frequency','mean_annual_stringency']).reset_index(drop=True)
    x=frame.frequency.to_numpy(float);y=frame.mean_annual_stringency.to_numpy(float)
    n=len(frame); xm=float(np.median(x));ym=float(np.median(y))
    valid_fit=n>=3 and len(set(x))>1 and len(set(y))>1
    rho=None;quadrants=None
    if valid_fit:
        slope,intercept=np.polyfit(x,y,1);residual=y-(intercept+slope*x)
        grid=np.linspace(min(x),max(x),160);fit=intercept+slope*grid
        se=np.sqrt(np.sum(residual**2)/(n-2));band=1.96*se*np.sqrt(1/n+(grid-x.mean())**2/np.sum((x-x.mean())**2))
        ax.fill_between(grid,fit-band,fit+band,color='#777777',alpha=.12,linewidth=0)
        ax.plot(grid,fit,color='#444444',lw=.9)
        ax.axvline(xm,color='#777777',ls=(0,(3,2)),lw=.65)
        ax.axhline(ym,color='#777777',ls=(0,(3,2)),lw=.65)
        rho=float(spearmanr(x,y).statistic)
        quadrants={'LF_LS':int(sum((x<xm)&(y<ym))),'LF_HS':int(sum((x<xm)&(y>=ym))),'HF_LS':int(sum((x>=xm)&(y<ym))),'HF_HS':int(sum((x>=xm)&(y>=ym)))}
        labels=list(dict.fromkeys([*np.argsort(residual)[-2:].tolist(),*np.argsort(residual)[:2].tolist()]))
        # Keep labels inside the data space but offset away from the nearest median.
        for i in labels:
            dx=4 if x[i]<=xm else -4;dy=5 if y[i]<=ym else -5
            overrides={('RE','GD'):(6,5),('RE','YN'):(4,-10),('RE','SX'):(20,14),('RE','SD'):(26,-1),('ECF','SD'):(7,7),('ECF','GX'):(1,18),('ECF','HB'):(28,-3),('ECF','JS'):(42,6),('TAX','TJ'):(-5,5),('TAX','JX'):(5,-9)}
            dx,dy=overrides.get((tool,frame.iloc[i].abbreviation),(dx,dy))
            ax.annotate(frame.iloc[i].abbreviation,(x[i],y[i]),xytext=(dx,dy),textcoords='offset points',fontsize=6,ha='left' if dx>0 else 'right',va='bottom' if dy>0 else 'top',arrowprops={'arrowstyle':'-','lw':.4,'color':'#777777','shrinkA':1,'shrinkB':3})
        ax.text(.035,.96,rf'$\rho_s$ = {rho:.2f}',transform=ax.transAxes,fontsize=6.7,va='top',bbox={'facecolor':'white','edgecolor':'none','pad':.6,'alpha':.9})
        for key,(tx,ty,ha,va) in {'LF_HS':(.035,.87,'left','top'),'HF_HS':(.97,.87,'right','top'),'LF_LS':(.035,.045,'left','bottom'),'HF_LS':(.97,.045,'right','bottom')}.items():
            ax.text(tx,ty,f'n={quadrants[key]}',transform=ax.transAxes,fontsize=5.8,color='#555555',ha=ha,va=va)
    for region in colors:
        sub=frame[frame.region==region]
        ax.scatter(sub.frequency,sub.mean_annual_stringency,s=22,marker=markers[region],c=colors[region],edgecolor='white',lw=.35,zorder=3)
    if not valid_fit:
        for _,r in frame.iterrows():
            ax.annotate(r.abbreviation,(r.frequency,r.mean_annual_stringency),xytext=(6,6),textcoords='offset points',fontsize=7)
        ax.set_xlim(0,max(2,float(max(x))+1));ax.set_ylim(min(y)-.5,max(y)+.5)
        ax.text(.05,.95,'One observed province\nNo correlation or linear fit',transform=ax.transAxes,fontsize=6.5,va='top')
        ax.set_xticks(range(int(max(x))+2));ax.set_yticks([1,1.5,2])
    else:
        ax.margins(x=.07)
        lo=min(float(y.min()),float((fit-band).min()));hi=max(float(y.max()),float((fit+band).max()));span=hi-lo
        ax.set_ylim(lo-.14*span,hi+.27*span)
    en=all_rows.iloc[0].tool_en
    title={'RE':'Renewable-energy funds','TR':'Technological-retrofit funds','GGC':'Greenhouse-gas-control funds','BFS':'Broad financial support'}.get(tool,en)
    ax.set_title(title,fontsize=7.7,pad=15)
    ax.text(.5,1.025,f'{n} of 30 provinces with observed scores',transform=ax.transAxes,ha='center',fontsize=5.9,color='#555555')
    ax.text(-.13,1.14,letter,transform=ax.transAxes,fontsize=10,fontweight='bold',va='top')
    ax.tick_params(labelsize=6.1,length=2,pad=1.6)
    statistics[tool]={'name':en,'n_observed':n,'n_no_observed_stringency':30-n,'spearman_rho':rho,'fit_available':valid_fit,'median_frequency':xm,'median_stringency':ym,'quadrants':quadrants,'missing_provinces':all_rows[all_rows.mean_annual_stringency.isna()].province_en.tolist()}

fig,axes=plt.subplots(3,3,figsize=(7.2,8.0))
for i,tool in enumerate(selected):panel(axes.ravel()[i],tool,chr(97+i))
handles=[Line2D([0],[0],marker=markers[g],color='none',markerfacecolor=colors[g],markeredgecolor='white',markersize=5,label=g) for g in colors]
handles += [Line2D([0],[0],color='#444444',lw=.9,label='Linear fit (95% normal-approximation band)'),Line2D([0],[0],color='#777777',lw=.8,ls=(0,(3,2)),label='Median reference')]
fig.legend(handles=handles,loc='lower center',bbox_to_anchor=(.52,.010),ncol=3,frameon=False,fontsize=6.2,columnspacing=1.5,handlelength=1.8)
fig.supxlabel('Policy frequency (coded occurrences, 2007–2022)',fontsize=8,y=.074)
fig.supylabel('Mean annual stringency score',fontsize=8,x=.012)
fig.subplots_adjust(left=.087,right=.985,top=.93,bottom=.13,wspace=.31,hspace=.48)
fig.savefig(ROOT/'Supplementary_Figure_policy_frequency_stringency_9tools.png',dpi=400,facecolor='white')
fig.savefig(ROOT/'Supplementary_Figure_policy_frequency_stringency_9tools.pdf',facecolor='white')
plt.close(fig)
# Individual panels are provided at larger size for reuse; no inference changes.
for i,tool in enumerate(selected):
    fig,ax=plt.subplots(figsize=(3.4,3.25));panel(ax,tool,chr(97+i))
    ax.set_xlabel('Policy frequency',fontsize=8);ax.set_ylabel('Mean annual stringency score',fontsize=8)
    fig.subplots_adjust(left=.19,right=.96,top=.82,bottom=.17)
    fig.savefig(ROOT/f'panel_{chr(97+i)}_{tool}.png',dpi=350,facecolor='white')
    fig.savefig(ROOT/f'panel_{chr(97+i)}_{tool}.pdf',facecolor='white');plt.close(fig)
(ROOT/'figure_panel_statistics.json').write_text(json.dumps(statistics,ensure_ascii=False,indent=2),encoding='utf-8')
summary=pd.read_csv(ROOT/'summary_by_tool_and_group.csv',encoding='utf-8-sig')
for metric,name in [('frequency_mean_per_province','Supplementary_Table_policy_frequency.csv'),('stringency_equal_province_mean','Supplementary_Table_policy_stringency.csv')]:
    table=summary.pivot(index=['tool','tool_en'],columns='group',values=metric).reindex([(r.tool,r.tool_en) for _,r in summary[summary.group=='National'].iterrows()])
    table[['National','East','Central','West']].to_csv(ROOT/name,encoding='utf-8-sig')
print(json.dumps(statistics,ensure_ascii=False,indent=2))
