#!/usr/bin/env python3
"""UI 코드 경로 스모크 테스트 — DOM/Canvas를 흉내 내어 boot → loop → 탭/모달 핸들러가 예외 없이 도는지 확인."""
import re
import sys
from pathlib import Path

import quickjs

ROOT = Path(__file__).resolve().parents[2]
HTML = ROOT / 'mini-apps' / 'hotel-tycoon' / 'index.html'

PRELUDE = r"""
var __store = {};
globalThis.localStorage = {
  getItem: function (k) { return Object.prototype.hasOwnProperty.call(__store, k) ? __store[k] : null; },
  setItem: function (k, v) { __store[k] = String(v); },
  removeItem: function (k) { delete __store[k]; }
};
var __rafCb = null;
globalThis.requestAnimationFrame = function (cb) { __rafCb = cb; return 1; };
globalThis.setTimeout = function () { return 1; };
globalThis.clearTimeout = function () {};
globalThis.performance = { now: function () { return __nowT; } };
var __nowT = 0;

function El(id) {
  this.id = id || '';
  this.textContent = '';
  this.innerHTML = '';
  this.dataset = {};
  this.style = {};
  this._listeners = {};
  this._children = {};
  var self = this;
  this.classList = {
    _set: {},
    add: function (c) { this._set[c] = 1; },
    remove: function (c) { delete this._set[c]; },
    toggle: function (c, force) { if (force === undefined) { if (this._set[c]) delete this._set[c]; else this._set[c] = 1; } else if (force) this._set[c] = 1; else delete this._set[c]; },
    contains: function (c) { return !!this._set[c]; }
  };
}
El.prototype.addEventListener = function (t, fn) { (this._listeners[t] = this._listeners[t] || []).push(fn); };
El.prototype.dispatch = function (t, ev) { (this._listeners[t] || []).forEach(function (fn) { fn(ev || {}); }); };
El.prototype.querySelector = function (sel) { if (!this._children[sel]) this._children[sel] = new El(sel); return this._children[sel]; };
El.prototype.querySelectorAll = function () { return []; };
El.prototype.getBoundingClientRect = function () { return { left: 0, top: 0, width: 390, height: 700 }; };
El.prototype.setPointerCapture = function () {};
El.prototype.closest = function () { return null; };

var __els = {};
function getEl(id) { if (!__els[id]) __els[id] = new El(id); return __els[id]; }

var __ctx2d = {};
['clearRect', 'save', 'restore', 'translate', 'scale', 'fillRect', 'strokeRect', 'beginPath', 'roundRect', 'fill', 'stroke', 'arc', 'ellipse', 'moveTo', 'lineTo', 'arcTo', 'closePath', 'fillText', 'strokeText', 'setLineDash', 'rect', 'setTransform', 'rotate', 'clip', 'quadraticCurveTo', 'bezierCurveTo', 'drawImage'].forEach(function (m) { __ctx2d[m] = function () {}; });
__ctx2d.measureText = function (s) { return { width: String(s).length * 7 }; };
__ctx2d.createLinearGradient = function () { return { addColorStop: function () {} }; };
__ctx2d.createRadialGradient = function () { return { addColorStop: function () {} }; };
getEl('mapCanvas').getContext = function () { return __ctx2d; };
getEl('viewport').clientWidth = 390; getEl('viewport').clientHeight = 560;

var __modeBtns = ['build', 'zone', 'item', 'staff', 'ops'].map(function (m) { var e = new El('mode-' + m); e.dataset.mode = m; return e; });
var __spdBtns = ['0', '1', '2', '3'].map(function (m) { var e = new El('spd-' + m); e.dataset.spd = m; return e; });

globalThis.document = {
  getElementById: function (id) { return getEl(id); },
  querySelectorAll: function (sel) {
    if (sel === '.mode-btn') return __modeBtns;
    if (sel === '.spd-btn') return __spdBtns;
    return [];
  },
  addEventListener: function () {},
  visibilityState: 'visible'
};
globalThis.window = {
  __HA_HEADLESS__: false,
  devicePixelRatio: 2,
  addEventListener: function () {},
  __triggerMode: function (m) { for (var i = 0; i < __modeBtns.length; i++) if (__modeBtns[i].dataset.mode === m) __modeBtns[i].dispatch('click'); },
  __spd: __spdBtns,
  __els: __els
};
if (typeof CanvasRenderingContext2D === 'undefined') { globalThis.CanvasRenderingContext2D = function () {}; CanvasRenderingContext2D.prototype = {}; }
"""

SMOKE = r"""
(function () {
  var out = [];
  var w = window;
  function step(ts) { __nowT = ts; var cb = __rafCb; __rafCb = null; if (cb) cb(ts); }
  // boot already ran at script load (requestAnimationFrame captured)
  out.push('boot: moneyPill=' + w.__els.moneyPill.textContent + ' | dayPill=' + w.__els.dayPill.textContent + ' | stripLen=' + w.__els.toolStrip.innerHTML.length);
  for (var i = 1; i <= 10; i++) step(1000 + i * 60);
  var HA = w.__HA;
  out.push('after 10 frames: gameTime=' + HA.G.gameTime.toFixed(2) + ' stripLen=' + w.__els.toolStrip.innerHTML.length);
  ['zone', 'item', 'staff', 'ops', 'build'].forEach(function (m) {
    w.__triggerMode(m);
    out.push('mode ' + m + ': stripLen=' + w.__els.toolStrip.innerHTML.length + ' filterLen=' + w.__els.filterBar.innerHTML.length);
  });
  // 툴 카드 클릭(이벤트 위임 핸들러)
  function clickTool(tool) {
    w.__els.toolStrip.dispatch('click', { target: { closest: function () { return { dataset: { tool: tool } }; } } });
  }
  clickTool('floor:wood'); clickTool('autowall'); clickTool('autowall');
  w.__triggerMode('zone'); clickTool('zone:room');
  w.__triggerMode('item'); clickTool('item:bed_002'); clickTool('item:bed_030'); // 두 번째는 잠김
  clickTool('item:room_002');
  out.push('rotBtn class hidden=' + w.__els.rotBtn.classList.contains('hidden'));
  w.__els.rotBtn.dispatch('click');
  w.__els.filterBar.dispatch('click', { target: { closest: function () { return { dataset: { filter: 'room' } }; } } });
  w.__triggerMode('staff'); clickTool('hire:cleaner');
  out.push('staff after hire: ' + HA.G.staff.length + ' cash=' + Math.round(HA.G.cash));
  w.__triggerMode('ops');
  ['ops:daily', 'ops:reviews', 'ops:goals', 'ops:rep', 'ops:stafflist', 'ops:save'].forEach(function (op) {
    clickTool(op);
    out.push(op + ': modalTitle=' + w.__els.modalTitle.textContent + ' | bodyLen=' + w.__els.modalBody.innerHTML.length);
  });
  // 확장 모달
  w.__els.expandBtn.dispatch('click');
  out.push('expand modal: ' + w.__els.modalTitle.textContent + ' bodyLen=' + w.__els.modalBody.innerHTML.length);
  // 리뷰가 생기도록 시뮬레이션 후 리뷰 모달 다시
  HA.simulateSeconds(45);
  step(5000); step(5060);
  clickTool('ops:reviews');
  out.push('reviews modal bodyLen=' + w.__els.modalBody.innerHTML.length + ' reviews=' + HA.G.stats.reviewsTotal);
  // 목표 달성 훅(모달)
  HA.checkGoals();
  out.push('goal modal: ' + w.__els.modalTitle.textContent + ' bodyLen=' + w.__els.modalBody.innerHTML.length);
  // 점검 패널 토글
  w.__els.inspectToggle.dispatch('click');
  out.push('inspector shown=' + w.__els.inspectPanel.classList.contains('show') + ' bodyLen=' + w.__els.inspectBody.innerHTML.length);
  // 새 게임 모달
  clickTool('ops:reset');
  out.push('reset modal: ' + w.__els.modalTitle.textContent);
  // 포인터 입력 시뮬레이션: 구역 칠하기 드래그
  var vp = w.__els.viewport;
  HA.newGame();
  vp.dispatch('pointerdown', { pointerId: 1, clientX: 100, clientY: 300 });
  vp.dispatch('pointermove', { pointerId: 1, clientX: 160, clientY: 360 });
  vp.dispatch('pointerup', { pointerId: 1, clientX: 160, clientY: 360 });
  out.push('after pointer drag: zones=' + HA.G.zones.length);
  step(6000);
  out.push('render after input: ok');
  return out.join('\n');
})();
"""


def main():
    src = HTML.read_text(encoding='utf-8')
    js = re.search(r'<script>(.*)</script>', src, re.S).group(1)
    ctx = quickjs.Context()
    ctx.eval(PRELUDE)
    try:
        ctx.eval(js)
    except Exception as e:  # noqa: BLE001
        print('[ui] script eval FAILED:', e)
        sys.exit(1)
    try:
        out = ctx.eval(SMOKE)
    except Exception as e:  # noqa: BLE001
        print('[ui] smoke FAILED:', e)
        sys.exit(1)
    print(out)
    print('\n[ui] smoke finished without exceptions')


if __name__ == '__main__':
    main()
