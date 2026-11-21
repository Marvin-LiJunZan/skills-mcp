import importlib.util,collections
p=r'C:\JunzanLi_project\skills\ccc-literature-scout\ccc_literature_tool.py';s=importlib.util.spec_from_file_location('ccc_lit',p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
for q in ['large language model AND agent','concrete AND constitutive','scientific chart AND extraction']:
 x=m.WoSClarivateFetcher.search(q,limit=50); yrs=[p.year for p in x];print(q,'N',len(x),'year_min',min([y for y in yrs if y] or [0]),'recent',sum(1 for y in yrs if y and int(y)>=2021),'years',collections.Counter(yrs).most_common(8))
