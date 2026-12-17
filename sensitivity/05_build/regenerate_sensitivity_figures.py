from pathlib import Path
import csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
B=Path(__file__).resolve().parents[1];O=B/'output';O.mkdir(exist_ok=True)
def read(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
specs=read(B/'02_model/summary/specification_summary.csv')
scenarios=read(B/'03_matching/results/scenario_summary.csv')
labels={'baseline':'Baseline α = 0.05','alpha_0001':'α = 0.001','alpha_001':'α = 0.01','alpha_010':'α = 0.10','with_iis':'Add impulse indicators','no_province_trend':'Omit province trends','no_energy_intensity':'Omit energy intensity','no_gdp_squared':'Omit squared log GDP'}
windows={'B1':'[−1, 0]','B2':'[−2, 0]','B3':'[−3, 0]','S2':'[−2, +2]','S3':'[−3, +3]'}
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.spines.top':False,'axes.spines.right':False})
fig,axs=plt.subplots(1,2,figsize=(7.1,4.2),gridspec_kw={'width_ratios':[1.45,1]})
ys=list(range(len(specs)))
for off,col,field,lab in [(-.15,'#777777','retained_exact','Same year'),(.15,'#2471a3','retained_pm2','Within 2 years')]:
    axs[0].barh([y+off for y in ys],[int(r[field]) for r in specs],height=.28,color=col,label=lab)
axs[0].set_yticks(ys,[labels[r['spec']] for r in specs],fontsize=8);axs[0].invert_yaxis();axs[0].set_xlim(0,25);axs[0].set_xticks([0,6,12,18,24]);axs[0].set_xlabel('Retained baseline breaks (of 24)');axs[0].legend(fontsize=7,loc='lower left',bbox_to_anchor=(0,1.02),frameon=False)
axs[1].barh(ys,[float(r['matched_pm2_mean_abs_magnitude_diff_pp']) for r in specs],color='#aa6e39',height=.55)
axs[1].set_yticks(ys,[]);axs[1].invert_yaxis();axs[1].set_xlabel('Mean absolute magnitude\ndifference (percentage points)');axs[1].set_title('Among matched breaks',fontsize=9)
fig.tight_layout();fig.savefig(O/'Supplementary_Figure_2_model_sensitivity.png',dpi=230);fig.savefig(O/'Supplementary_Figure_2_model_sensitivity.pdf');plt.close(fig)
fig,axs=plt.subplots(1,2,figsize=(7.1,3.4))
for s,c,marker in [('E0','#2471a3','o'),('E1','#b85c38','s')]:
    rr=[r for r in scenarios if r['scenario']==s];xx=list(range(5))
    axs[0].plot(xx,[int(r['matched_breaks']) for r in rr],color=c,marker=marker,label=s)
    axs[1].plot(xx,[float(r['mean_episode_tool_jaccard']) for r in rr],color=c,marker=marker,label=s)
for ax in axs:ax.set_xticks(range(5),[windows[k] for k in windows],rotation=28,ha='right',fontsize=8);ax.set_xlabel('Policy year minus break year');ax.legend(frameon=False,fontsize=8)
axs[0].set_ylabel('Matched breaks');axs[0].set_yticks([22,23,24]);axs[0].set_ylim(21.7,24.3)
axs[1].set_ylabel('Mean tool-set Jaccard');axs[1].set_ylim(0,1.05)
fig.tight_layout();fig.savefig(O/'Supplementary_Figure_3_matching_sensitivity.png',dpi=230);fig.savefig(O/'Supplementary_Figure_3_matching_sensitivity.pdf');plt.close(fig)
