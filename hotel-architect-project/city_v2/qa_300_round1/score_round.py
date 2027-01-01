#!/usr/bin/env python3
"""Fixed, observable automated QA proxy rubric. Not real-user or subjective reviewer scores."""
import argparse,json,math,collections,statistics,pathlib
def robust(row,typ):
 l=row.get('log',{});st=l.get('strict',{});ret={}
 fails=len(l.get('fails',[]));errors=bool(row.get('failed') or row.get('consoleErrors') or row.get('diagErrors') or l.get('diagErrors'))
 mismatch=l.get('costCheck',{}).get('mismatch',0);negative=bool(l.get('negativeCash'))
 rr=l.get('reloadCheck',{})
 bad_reload=typ=='quality' and rr.get('ok') is not True
 critical=errors or mismatch>0 or negative or bad_reload or rr.get('duplicatePayout') is True
 nzone=sum(bool(x) for x in st.get('unlocked',[]));nbuilt=len(st.get('built',[]));nup=len(st.get('upgraded',[]));settled=sum(x>0 for x in st.get('settled',[]));draft=st.get('draft',0)>0;rerolls=st.get('rerolls',0)>0;bn=st.get('bn',0)>0
 coverage=(nzone/5*10+nbuilt/16*12+nup/5*6+settled/5*7+3*draft+2*rerolls+5*bn)
 # 45 points are identical all groups. Missing coverage does not get disguised as subjective satisfaction.
 news=set(st.get('news',[]));milestones={'unlock-1','unlock-2','unlock-3','unlock-4','first-settle-0','first-settle-2','first-settle-3','first-settle-4','soft-first-release','network-trade','network-game','network-all'}
 nms=len(news&milestones);roles=len(set(st.get('gradeRoles',[]))-{''});pos=sum(x>0 for x in st.get('earned',[]))
 net_ok=all(x.get('gross',0)-x.get('cost',0)==x.get('net',0) and x.get('cost',0)>0 for x in st.get('economic',[]) if x['zi']>=2) and len(st.get('economic',[]))==5
 if typ=='story':
  ret={'coverage':coverage,'earned_milestones':15*nms/max(1,len(milestones)),'distinct_staff_roles':min(10,roles*2),'income_across_city':10*pos/5,'release_and_staff_story':5*('soft-first-release' in news)+5*('hire-1' in news),'action_smoothness':10-min(10,fails*1.5)}
 elif typ=='quality':
  ret={'coverage':coverage,'reload_consistency':20*(rr.get('ok') is True),'no_errors':10*(not errors),'transaction_amounts':10*(not mismatch and not negative),'net_ledger':10*net_ok,'action_smoothness':5-min(5,fails)}
 else:
  # Critics are scripted behavior proxies, not actual human criticism; cold subgroup separately reported.
  ret={'coverage':coverage,'economic_path':10*pos/5,'net_ledger':10*net_ok,'workforce_choice':min(10,2*roles),'milestone_structure':10*nms/max(1,len(milestones)),'no_errors':10*(not errors and not negative and not mismatch),'action_smoothness':5-min(5,fails)}
 score=round(sum(ret.values()),2)
 if critical:score=min(score,59.0)
 if not st.get('ok'):score=min(score,89.0)
 return {'score':score,'critical':bool(critical),'coverage':bool(st.get('ok')),'components':ret,'actionFailures':fails,'cold':row.get('params',{}).get('cold',False),'coldFirstIncomeAt':l.get('personaPhase',{}).get('cold',{}).get('firstIncomeAt'),'newsCount':nms}
def main():
 p=argparse.ArgumentParser();p.add_argument('round');a=p.parse_args();root=pathlib.Path(a.round);out={}
 for typ in ['story','quality','critic']:
  f=root/(typ+'.jsonl')
  if not f.exists():continue
  raw=[json.loads(s) for s in f.read_text().splitlines() if s.strip()];r=[robust(x,typ) for x in raw];scores=sorted(x['score'] for x in r)
  if not scores:continue
  p10=scores[max(0,math.ceil(len(scores)*.1)-1)]
  crit=sum(x['critical'] for x in r);cov=sum(x['coverage'] for x in r)
  out[typ]={'n':len(r),'mean':round(statistics.mean(scores),2),'p10':p10,'min':scores[0],'critical':crit,'coverage_pass':cov,'action_failures':sum(x['actionFailures'] for x in r),'gate':len(r)==100 and statistics.mean(scores)>=90 and p10>=90 and cov==100 and crit==0,'components_mean':{k:round(statistics.mean(x['components'][k] for x in r),2) for k in r[0]['components']}}
  if typ=='critic':
   cold=[x['coldFirstIncomeAt'] for x in r if x['cold']];good=sorted(x for x in cold if x is not None)
   out[typ]['unboosted_opening']={'n':len(cold),'income_seen':len(good),'median_first_income_sim_seconds':statistics.median(good) if good else None}
 report={'warning':'3 behavior types × 100 actual engine sessions; scripted QA proxy, not 300 human reviews or subjective aesthetic ratings. QA-accelerated path is reported separately from cold opening.','root':str(root),'groups':out,'gate':len(out)==3 and all(v['gate'] for v in out.values())}
 (root/'score_summary.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));print(json.dumps(report,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
