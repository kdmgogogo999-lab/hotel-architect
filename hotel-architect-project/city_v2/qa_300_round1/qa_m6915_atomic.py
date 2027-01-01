#!/usr/bin/env python3
from runner_common import *
from playwright.sync_api import sync_playwright
OUT=Path('/workspace/scratch/8dfaa673cc93/city-qa-runs/m6915-atomic');OUT.mkdir(parents=True,exist_ok=True)
srv,port=server();url=f'http://127.0.0.1:{port}/index.html'
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ.get('CITY_QA_CHROMIUM','/tmp/chromium'),args=WEBGL_OFF)
 ctx=new_ctx(b,699);pg=ctx.new_page();errs=boot(pg,url)
 report=pg.evaluate('''()=>{const C=__CITY680__,checks=[],proto=Storage.prototype,orig=proto.setItem,origGet=proto.getItem;
 C.debugSetCash(20000000);C.saveNow();
 function signature(){let s=C.state();return JSON.stringify({cash:s.cash,seq:s.seq,network:s.network,industry:s.industry,news:s.news,newsSeen:s.newsSeen,zones:s.zones.map(z=>({u:z.unlocked,corr:z.corridor,rooms:z.rooms.map(r=>({uid:r.uid,def:r.defId,lv:r.lv,tier:r.tier,seats:r.seats})),staff:z.staff.map(q=>({uid:q.uid,role:q.role,kind:q.kind})),crew:z.crew.map(q=>({uid:q.uid,kind:q.kind})),wh:z.wh,proj:z.proj,draft:z.draft}))});}
 function act(name,fn){
  const before=signature(),raw=localStorage.getItem('city.v1.state');let cases=[];
  for(const mode of ['throw','silent','corrupt_once','read_failure']){
   let called=0;
   try{
    if(mode==='read_failure')proto.getItem=function(k){if(k==='city.v1.state')throw new Error('read lost');return origGet.call(this,k);};
    else proto.setItem=function(k,v){if(k!=='city.v1.state')return orig.call(this,k,v);called++;
     if(mode==='throw')throw new Error('disk full');
     if(mode==='silent')return;
     if(mode==='corrupt_once'&&called===1)return orig.call(this,k,v+'X');
     return orig.call(this,k,v);
    };
    let r=fn();cases.push({mode,ret:r,unchanged:signature()===before});
   }finally{proto.setItem=orig;proto.getItem=origGet;}
   cases[cases.length-1].diskSame=localStorage.getItem('city.v1.state')===raw;
  }
  const ok=fn();checks.push({name,cases,successfulRetry:ok===true,changed:signature()!==before});
 }
 let room=()=>C.state().zones[C.state().cur].rooms[0].uid;
 let slot=C.slotList().corridor[0];act('corridor',()=>C.extendCorridor(slot.x,slot.y));
 let rk=C.slotList().room[0].key;act('build',()=>C.buildRoom(rk,'line'));
 act('upgrade',()=>C.upgradeRoom(room(),true));
 act('worker_hire',()=>C.hire('worker'));
 act('courier_hire',()=>C.hire('courier'));
 act('warehouse',()=>C.upgradeWh(true));
 act('tier',()=>C.switchTier(room(),1));
 C.switchZone(1);act('unlock',()=>C.unlockZone(1));
 let s=C.slotList().room[0].key;act('soft_build',()=>C.buildRoom(s,'app'));
 act('seat_hire',()=>C.seatHire(room(),0,'worker'));
 act('seat_fire',()=>C.seatFire(room(),0));
 C.openDraftModal(null);act('draft_reroll',()=>C.draftReroll());
 C.openDraftModal(null);act('draft_hire',()=>C.draftHire(0));
 act('project_tier',()=>C.setProjectTier(1));document.getElementById('sheetBg').hidden=true;
 act('server',()=>C.upgradeWh(true));
 for(let i=0;i<4000&&C.projInfo().phase!=='bug';i++)C.tick(.05);
 if(C.projInfo().phase!=='bug')throw new Error('bug phase unavailable');
 act('bug_reward',()=>C.tapBug(0));
 return {checks,all:checks.every(c=>c.successfulRetry&&c.changed&&c.cases.every(x=>x.ret===false&&x.unchanged&&x.diskSame)),diag:C.diag.errors};
 }''')
 if not report['all']:
  print(json.dumps([x for x in report['checks'] if not x['successfulRetry'] or not x['changed'] or any(not (y['ret'] is False and y['unchanged'] and y['diskSame']) for y in x['cases'])],ensure_ascii=False));raise AssertionError('atomic failures')
 assert not errs and not report['diag'],(errs,report['diag'])
 report['consoleErrors']=errs;report['build']=pg.evaluate('()=>__CITY680__.build')
 (OUT/'atomic_report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));print(json.dumps({'build':report['build'],'actions':len(report['checks']),'injectedFailureCases':sum(len(x['cases']) for x in report['checks']),'successfulRetries':sum(x['successfulRetry'] for x in report['checks']),'all':report['all']},ensure_ascii=False));b.close()
srv.shutdown()
