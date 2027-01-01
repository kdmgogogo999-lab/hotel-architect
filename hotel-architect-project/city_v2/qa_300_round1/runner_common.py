#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""qa_300_round1 공통 유틸 — 로컬 서버 · Playwright 부팅 · 시드 주입."""
import os, sys, json, time, threading, http.server, socketserver, functools, hashlib
from pathlib import Path

os.environ["LD_LIBRARY_PATH"] = (
    "/workspace/tmp/libs/usr/lib/x86_64-linux-gnu:/workspace/tmp/libs/x86_64-linux-gnu:" + os.environ.get("LD_LIBRARY_PATH", ""))
sys.path.append('/usr/local/lib/python3.12/site-packages')
sys.path.append('/workspace/tmp/pw/lib/python3.12/site-packages')

HERE = Path(__file__).resolve().parent
CITY = HERE.parent
DIST = CITY / 'dist'
PROJ = CITY.parent
SHOTS = PROJ / 'screenshots'
WEBGL_OFF = ['--disable-webgl', '--disable-webgl2', '--disable-3d-apis']
AGENT_JS = (HERE / 'sim_agent.js').read_text(encoding='utf-8')


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


class Q(socketserver.TCPServer):
    allow_reuse_address = True


def server():
    srv = Q(('127.0.0.1', 0), functools.partial(H, directory=str(DIST)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, srv.server_address[1]


def md5(p):
    return hashlib.md5(Path(p).read_bytes()).hexdigest()


def seed_init_script(seed):
    # 게임 내부 Math.random(드래프트 후보·등급·버그 수)을 세션 시드로 고정 + 최초 1회만 저장소 초기화
    return (
        "(function(){try{if(!sessionStorage.getItem('__qa_seeded')){sessionStorage.setItem('__qa_seeded','1');"
        "localStorage.clear();} }catch(e){}})();\n"
        "(function(){ let s=%d>>>0; Math.random=function(){ s=(s+0x6D2B79F5)>>>0; let t=Math.imul(s^(s>>>15),1|s); "
        "t=(t+Math.imul(t^(t>>>7),61|t))^t; return ((t^(t>>>14))>>>0)/4294967296; }; })();" % seed
    )


def new_ctx(b, seed):
    ctx = b.new_context(viewport={'width': 384, 'height': 824}, device_scale_factor=2, locale='ko-KR')
    ctx.add_init_script(seed_init_script(seed))
    ctx.add_init_script("""(()=>{let h;Object.defineProperty(window,'__CITY680__',{configurable:true,get(){return h},set(v){h=v;if(v&&v.debugFreeze)v.debugFreeze(true)}})})()""")
    return ctx


def boot(pg, URL, settle=0):
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:240]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:400]))
    pg.goto(URL, wait_until='load')
    pg.wait_for_function("() => window.__CITY680__ && window.__CITY680__.diag && window.__CITY680__.diag.ready === true", timeout=9000)
    if settle:
        pg.wait_for_timeout(settle)
    pg.evaluate(AGENT_JS)
    return errs
