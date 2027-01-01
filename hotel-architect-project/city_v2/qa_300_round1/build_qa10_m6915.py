from pathlib import Path
import hashlib
R=Path('/workspace/scratch/8dfaa673cc93/city-qa-runs');src=R/'m6915-engine/dist/index.html';s=src.read_text()
assert hashlib.sha256(src.read_bytes()).hexdigest()=='734ab534351327f73aed3dc68ae2e52d714d6418626858e7e575e6cf41f31d95'
needle='<button id="newsBtn" class="hud-news"'
assert s.count(needle)==1
s=s.replace(needle,'<button id="qaSpeedBtn" class="qa-speed" type="button" aria-label="검수 배속 전환" aria-pressed="true">10×</button>'+needle)
needle='</style>\n</head>';assert needle in s
s=s.replace(needle,'.qa-speed{flex:0 0 auto;border:1px solid #ffd35c;border-radius:8px;background:#493816;color:#ffe6a5;font-size:12px;font-weight:900;padding:4px 8px;min-width:44px;min-height:28px}.qa-speed[aria-pressed="false"]{border-color:#91a4cf;background:#202c3f;color:#e3eaff}.hud-title b{min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.hud-title .hud-build{white-space:nowrap}\n'+needle,1)
needle='  var lastTs = 0, hudAt = 0, saveAt = 0, booted = false;';assert s.count(needle)==1
s=s.replace(needle,"""  var qaSpeed=10,qaSimSeconds=0;
  try{if(sessionStorage.getItem('city.qa.speed')==='1')qaSpeed=1;}catch(e){}
  function renderQASpeed(){var b=$('qaSpeedBtn');if(!b)return;b.textContent=qaSpeed+'×';b.setAttribute('aria-pressed',String(qaSpeed===10));b.title='검수 속도 '+qaSpeed+'배';diag.qaSpeed=qaSpeed;diag.qaSimSeconds=qaSimSeconds;}
  function toggleQASpeed(){qaSpeed=qaSpeed===10?1:10;try{sessionStorage.setItem('city.qa.speed',String(qaSpeed));}catch(e){}renderQASpeed();}
"""+needle)
needle="      try { tick(dt); } catch (e) { diag.errors.push('tick:' + String(e && e.message || e).slice(0, 120)); }";assert s.count(needle)==1
s=s.replace(needle,"""      try {if(!storageUncertain){var elapsed=dt*qaSpeed,steps=qaSpeed===1?1:Math.max(1,Math.ceil(elapsed/.05));for(var sub=0;sub<steps;sub++){if(storageUncertain)break;tick(elapsed/steps);qaSimSeconds+=elapsed/steps;}diag.qaSimSeconds=qaSimSeconds;}}catch(e){diag.errors.push('tick:'+String(e&&e.message||e).slice(0,120));}""")
needle="    $('newsBtn').addEventListener('click',openNews);";assert s.count(needle)==1
s=s.replace(needle,needle+"\n    $('qaSpeedBtn').addEventListener('click',toggleQASpeed);renderQASpeed();")
out=R/'m6915-qa10-engine/dist/index.html';out.parent.mkdir(parents=True,exist_ok=True);out.write_text(s)
print('QA10',out.stat().st_size,hashlib.sha256(out.read_bytes()).hexdigest())
