#!/usr/bin/env python3
"""Runs the existing real-game Playwright QA in durable JSONL checkpoints."""
import argparse,json,time,os,hashlib
from pathlib import Path
from runner_common import *
from runner import run_one
from playwright.sync_api import sync_playwright
def main():
 p=argparse.ArgumentParser();p.add_argument('--out',required=True);p.add_argument('--n',type=int,default=100);p.add_argument('--type',default='all');p.add_argument('--seed-base',type=int,default=1000);p.add_argument('--max-new',type=int,default=10000);a=p.parse_args()
 dest=Path(a.out);dest.mkdir(parents=True,exist_ok=True); digest=hashlib.sha256((DIST/'index.html').read_bytes()).hexdigest()
 meta=dest/'meta.json'
 if meta.exists():
  assert json.loads(meta.read_text())['sha256']==digest,'Build changed; choose a new round output'
 else: meta.write_text(json.dumps({'sha256':digest,'n_per_group':a.n,'seed_base':a.seed_base,'started':time.strftime('%Y-%m-%d %H:%M:%S')},indent=2))
 srv,port=server();url=f'http://127.0.0.1:{port}/index.html';new=0
 with sync_playwright() as pw:
  b=pw.chromium.launch(executable_path=os.environ.get('CITY_QA_CHROMIUM') or None,args=WEBGL_OFF)
  for typ in (['story','quality','critic'] if a.type=='all' else [a.type]):
   f=dest/(typ+'.jsonl'); done={json.loads(line)['index'] for line in f.read_text().splitlines() if line.strip()} if f.exists() else set();base={'story':100000,'quality':200000,'critic':300000}[typ]+a.seed_base
   with f.open('a') as out:
    for i in range(a.n):
     if i in done: continue
     if new>=a.max_new: break
     rec=run_one(b,url,typ,i,base+i+1);out.write(json.dumps(rec,ensure_ascii=False)+'\n');out.flush();os.fsync(out.fileno());done.add(i);new+=1
     if len(done)%10==0 or len(done)==1: print(f'{typ} {len(done)}/{a.n} last={rec["sec"]}s failed={rec["failed"]}',flush=True)
   print(f'{typ} checkpoint {len(done)}/{a.n}',flush=True)
  b.close()
 srv.shutdown();print('NEW',new,flush=True)
if __name__=='__main__':main()
