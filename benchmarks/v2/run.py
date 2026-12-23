import csv, json, os, platform, random, statistics, subprocess
from pathlib import Path
from statistics import median

out = Path('build/v2/report')
out.mkdir(exist_ok=False)
if hasattr(os, 'sched_getaffinity'):
    os.sched_setaffinity(0, {min(os.sched_getaffinity(0))})
def cmd(*args):
    return subprocess.check_output(args,text=True).strip()
meta = dict(original='f6ab2a2591313748b8925ff5a5cb65f546847af2',
            modified=cmd('git','rev-parse','HEAD'), compiler=cmd('g++','--version').splitlines()[0],
            os=platform.platform(), cpu=cmd('lscpu'), threads=1, updates=16384, reads=1024)
(out/'environment.json').write_text(json.dumps(meta,indent=2))
loads = ['hot','wide','phase']
modes = ['original','control','base','fixed','adaptive','reverse','early','fused','combined']
seeds = range(100,112)
def run(seed,load,mode,stage):
    binary='original' if mode in ('original','control') else 'modified'
    args=[f'build/v2/{binary}','1024',str(seed),load,mode,'512' if mode=='fixed' else '256',stage]
    try:
        return subprocess.check_output(args,text=True,timeout=30).strip().split(',')
    except Exception:
        print(args,flush=True)
        raise
checks={}
with (out/'checks.csv').open('w',newline='') as f:
    w=csv.writer(f)
    w.writerow('seed load mode folds removed merges bytes records exits reuses'.split())
    for load in loads+['toggle','cycle']:
        for seed in seeds if load in loads else [100,101]:
            for m in modes:
                row=run(seed,load,m,'verify')
                if m in ('reverse','early','fused','combined') and row[:5]!=checks[seed,load,'adaptive'][:5]:
                    raise RuntimeError((seed,load,m,'counter mismatch'))
                checks[seed,load,m]=row
                w.writerow([seed,load,m,*row])
print('Checked',len(checks),'cases',flush=True)
rng=random.Random(274)
pairs=[(s,l) for s in seeds for l in loads]
rng.shuffle(pairs)
data={}
with (out/'raw.csv').open('w',newline='') as f:
    w=csv.writer(f)
    w.writerow('seed load mode repeat p99_ns writes_s rss_kib service_ns'.split())
    for s,l in pairs:
        for rep in range(3):
            for m in rng.sample(modes,len(modes)):
                r=run(s,l,m,'time')
                w.writerow([s,l,m,rep,*r])
                data.setdefault((s,l,m),[]).append(list(map(float,r)))
# Median of three independent processes per trace, then paired ratios across seeds.
D={k:list(map(median,zip(*v))) for k,v in data.items()}
rows=[]
for l in loads:
    for m in modes[1:]:
        refs=['original']
        if m=='combined': refs+=['adaptive','fixed','reverse']
        if m in ('early','fused'): refs+=['reverse']
        for ref in refs:
            for i,metric in enumerate(['p99_ns','writes_s','rss_kib','service_ns']):
                delta=sorted(100*(D[s,l,m][i]/D[s,l,ref][i]-1) for s in seeds)
                # Exact order-statistic interval: 1 - 2*(1+12+66)/4096 = 96.14%.
                rows.append([l,m,ref,metric,median(delta),delta[2],delta[-3]])
with (out/'summary.csv').open('w',newline='') as f:
    w=csv.writer(f)
    w.writerow('load mode reference metric median_pct low_pct high_pct'.split())
    w.writerows(rows)

def result(load,metric,ref='original',mode='combined'):
    return next(row[4:] for row in rows if row[:4]==[load,mode,ref,metric])
def fmt(v):
    return f'{v[0]:+.1f}% [{v[1]:+.1f}, {v[2]:+.1f}]'
hot=result('hot','p99_ns')
noise=result('hot','p99_ns',mode='control')
benefit=hot[2]<0 and hot[0]<=-10 and abs(hot[0])>abs(noise[0])
gate=(benefit and result('wide','p99_ns')[0]<=5
      and all(result(l,'writes_s')[0]>=-5 and result(l,'rss_kib')[0]<=5 for l in loads))
lines=['# ارزیابی تجمیع درجا در RadixGraph',
       'ادعای مورد آزمون، کاهش صدک ۹۹ خواندن در بار پرتکرار با پنجرهٔ ۲۵۶ نسبت به کد اصلی f6ab2a2 است.',
       'شواهد اولیه برای بهبود خواندن داغ وجود دارد.' if benefit else 'بهبود خواندن داغ طبق معیار از پیش تعیین‌شده تأیید نشد.',
       'شرط‌های غربالگری برقرارند.' if gate else 'همهٔ شرط‌های پذیرش برقرار نیستند.',
       'اعداد تغییر درصدی میانه و بازهٔ رتبه‌ای ۹۶٫۱٪ هستند. کاهش زمان و افزایش توان مطلوب است.',
       '| بار | زمان P99 | توان نوشتن | مجموع زمان سرویس | اوج RSS |',
       '|---|---|---|---|---|']
for l in loads:
    lines.append('| '+l+' | '+' | '.join(fmt(result(l,k)) for k in ('p99_ns','writes_s','service_ns','rss_kib'))+' |')
lines.extend(['## آیا نسخهٔ دوم از تجمیع ساده بهتر است؟',
              'در بار داغ، تغییر توان نوشتن نسبت به نسخهٔ اول '+fmt(result('hot','writes_s','adaptive'))+' و نسبت به تجمیع ثابت ۵۱۲ '+fmt(result('hot','writes_s','fixed'))+' است.',
              'تغییر P99 داغ بین دو اجرای یکسان کد اصلی '+fmt(noise)+' است.',
              '## هزینهٔ منطقی',
              'برای هر بذر، خواندن‌ها پیش از تخلیهٔ نهایی شمارش شدند. کد اصلی شمارنده ندارد. Base مسیر بدون تجمیع در ساخت ابزارگذاری‌شده است.'])
for l in loads:
    for m in ['base','adaptive','combined']:
        values=[median(int(checks[s,l,m][i]) for s in seeds) for i in [0,2,4,5,6]]
        lines.append(f'- {l} / {m} — تجمیع، بازسازی، رکورد خوانده، خروج زودهنگام و استفادهٔ مجدد به‌ترتیب {values}')
lines.extend(['## دامنه',
              'یک رأس با ۱۰۲۴ همسایه، تک‌نخی، ۱۶۳۸۴ تغییر و ۱۰۲۴ خواندن. هر ۱۲ بذر سه تکرار دارد. نتیجه به بار هم‌زمان یا گراف واقعی تعمیم داده نمی‌شود. آزمون‌های ثانویه اکتشافی‌اند. بازه‌ها نوسان میان ماشین‌ها را پوشش نمی‌دهند.',
              'نسخهٔ آزمایش '+meta['modified']])
(out/'report.fa.md').write_text('\n\n'.join(lines[:5])+'\n\n'+'\n'.join(lines[5:10])+'\n\n'+'\n\n'.join(lines[10:])+'\n')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
fig,axes=plt.subplots(1,2,figsize=(13,6.8))
fig.subplots_adjust(left=.16,right=.95,top=.76,bottom=.2,wspace=.27)
fig.text(.06,.91,'Repeat-aware log folding',fontsize=24,weight='bold',color='#11344a')
fig.text(.06,.836,'Combined V2 vs original RadixGraph   /   1 CPU thread   /   1,024 neighbors   /   12 paired seeds',fontsize=13)
for ax,key,title,direction in zip(axes,['p99_ns','writes_s'],['Read P99   ·   lower is better','Write throughput   ·   higher is better'],[-1,1]):
    ax.axvline(0,color='#91a4b0',ls='--')
    for y,l in enumerate(loads):
        v,a,b=result(l,key)
        color='#03776c' if v*direction>0 else '#b54727'
        ax.errorbar(v,y,xerr=[[v-a],[b-v]],fmt='o',ms=10,capsize=6,color=color,lw=2.5)
        ax.annotate(f'{v:+.1f}%',(v,y),xytext=(0,14),textcoords='offset points',ha='center',color=color,weight='bold')
    ax.set_yticks(range(3),['Repeated','Dispersed','Phase shift'])
    ax.set_ylim(2.5,-.65)
    ax.margins(x=.2)
    ax.set_title(title,loc='left',weight='bold')
    ax.set_xlabel('Change from original (%)')
    for side in ('top','right','left'): ax.spines[side].set_visible(False)
fig.text(.06,.065,'Median paired change with 96.1% rank intervals. Synthetic workloads, three process repeats per seed. No concurrent writers.',fontsize=10)
fig.savefig(out/'comparison.png',dpi=180)
