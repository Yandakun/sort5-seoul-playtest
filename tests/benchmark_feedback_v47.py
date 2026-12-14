"""Paired comparison on the exact same mission/deal seeds."""
import os,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from benchmark_ai_v37 import play
from mission_rules import CITY_ORDER
N=int(sys.argv[1]) if len(sys.argv)>1 else 10
for city in CITY_ORDER:
    row=[]
    for mission in range(1,6):
        wins=[0,0]
        for seed in range(N):
            for mode_idx,mode in enumerate(('off','on')):
                os.environ['SORT5_FEEDBACK_V47']=mode
                wins[mode_idx]+=play(city,mission,seed)=='success'
        row.append(wins)
    print(city,row, 'SUM',[sum(x[j] for x in row) for j in (0,1)],flush=True)
