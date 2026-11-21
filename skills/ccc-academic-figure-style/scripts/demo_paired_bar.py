"""Paired-bar example with source-backed bridge construction values.

Usage: python demo_paired_bar.py --output-dir <workspace> [--font-file <CJK font>]
Requires matplotlib and numpy; never installs packages or writes to the skill.
"""
from pathlib import Path
import argparse,json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from paired_bar_style import paired_bar_panels

def main():
    p=argparse.ArgumentParser();p.add_argument('--output-dir',type=Path,required=True);p.add_argument('--font-file',type=Path);a=p.parse_args()
    fonts=['Times New Roman','DejaVu Serif']
    if a.font_file:
        font_manager.fontManager.addfont(str(a.font_file));fonts.insert(1,font_manager.FontProperties(fname=str(a.font_file)).get_name())
    plt.rcParams.update({'font.family':fonts,'mathtext.fontset':'stix','axes.unicode_minus':False,'svg.fonttype':'none'})
    panels=[{'values':[12,8],'ylabel':'时间 / d','caption':'(a) 拼装安装','ylim':(0,15)},
            {'values':[10,5],'ylabel':'时间 / h','caption':'(b) 模板调整','ylim':(0,13)},
            {'values':[5,3],'ylabel':'人数 / 人','caption':'(c) 相关操作人员','ylim':(0,6.5)},
            {'values':[9,7],'ylabel':'时间 / d','caption':'(d) 节段周期','ylim':(0,12)}]
    fig,axes=paired_bar_panels(panels,['传统\n挂篮','智慧\n造桥机'],figsize=(10.8,3.3),fontsize=13)
    a.output_dir.mkdir(parents=True,exist_ok=True)
    for ext in ['png','svg']:fig.savefig(a.output_dir/('paired_bar_bridge_example.'+ext),dpi=450,bbox_inches='tight',pad_inches=.04)
    plt.close(fig)
    (a.output_dir/'paired_bar_example_data.json').write_text(json.dumps({'source':'深江铁路智慧造桥机连续梁悬臂施工技术交流资料，2024-11-21','labels':['传统挂篮','智慧造桥机'],'panels':panels,'bar_width':.52,'xlim':[-.65,1.65],'colors':['#F3C172','#7FA5CD']},ensure_ascii=False,indent=2),encoding='utf-8')
    print(a.output_dir/'paired_bar_bridge_example.png')
if __name__=='__main__':main()
