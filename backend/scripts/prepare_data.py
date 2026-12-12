import argparse, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from engine import process, BASE
p=argparse.ArgumentParser(description='Build the offline discovery index from a CSV file.')
p.add_argument('input');p.add_argument('--output',default=str(BASE/'data'/'processed.json'));p.add_argument('--demo',action='store_true');p.add_argument('--ai',action='store_true');p.add_argument('--no-prefilter',action='store_true')
a=p.parse_args()
if 'uber' in Path(a.input).name.lower():p.error('Only Urban Company customer feedback is supported in this project.')
if a.ai:
    import os
    if not os.environ.get('GEMINI_API_KEY'):p.error('Set GEMINI_API_KEY in your shell before --ai')
r=process(a.input,a.output,a.demo,a.ai,a.no_prefilter)
print(f"Analyzed {len(r['reviews'])} reviews; duplicates {r['duplicates']}; AI failures {r['ai_failures']}; saved {a.output}")
