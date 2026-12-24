#!/usr/bin/env python3
"""Patch the RisingX single-page redesign with: dual entry, tiered pricing + compare, exchange linking,
Temu-style invites, earn/academy, brand licensing, policies. Input: ../index.html (live copy). Output: ../index.html"""
import json, re, subprocess, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from content import K, OVERRIDE, POL

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'base.html')
OUT = os.path.join(HERE, '..', 'index.html')
s = open(SRC, encoding='utf-8').read()

# ---------- zh-Hans conversion ----------
hant = {'K': {k: v[1] for k, v in K.items()}, 'O': {k: v[1] for k, v in OVERRIDE.items()}, 'P': POL['zh-Hant']}
open('/tmp/rx_hant.json', 'w').write(json.dumps(hant, ensure_ascii=False))
subprocess.run(['node', os.path.join(HERE, 'hans.mjs'), '/tmp/rx_hant.json', '/tmp/rx_hans.json'], check=True)
hans = json.load(open('/tmp/rx_hans.json'))
POL['zh-Hans'] = hans['P']

# ---------- dictionary ----------
ks = s.find('const KEYS="'); ke = s.find('".split(" ")', ks)
keys = s[ks + 12:ke].split(' ')
di = s.find('const D='); dj = s.find('};\nconst LANGS', di)
D = json.loads(s[di + 8:dj + 1])
col = {'en': 0, 'zh-Hant': 1, 'ko': 2}
for k, v in OVERRIDE.items():
    i = keys.index(k)
    for lg, c in col.items():
        D[lg][i] = v[c]
    D['zh-Hans'][i] = hans['O'][k]
new = list(K.keys())
for k in new:
    assert k not in keys, k
for lg, c in col.items():
    D[lg] += [K[k][c] for k in new]
D['zh-Hans'] += [hans['K'][k] for k in new]
keys += new
PF2 = {"en":"Telegram alerts","zh-Hans":"Telegram 提醒","zh-Hant":"Telegram 提醒","ja":"Telegram通知","ko":"텔레그램 알림","vi":"Thông báo Telegram","th":"แจ้งเตือน Telegram","id":"Notifikasi Telegram","ms":"Makluman Telegram","hi":"Telegram अलर्ट","ar":"تنبيهات Telegram","tr":"Telegram bildirimleri","ru":"Уведомления в Telegram","es":"Alertas por Telegram","pt":"Alertas no Telegram","fr":"Alertes Telegram","de":"Telegram-Alerts"}
pi = keys.index('pf2')
for lg in D:
    if lg in PF2 and pi < len(D[lg]): D[lg][pi] = PF2[lg]
ri = keys.index('radar')
for lg in D:
    if D[lg][ri]: D[lg][ri] = D[lg][ri].replace('300+', '370+')
s = s[:ks + 12] + ' '.join(keys) + s[ke:]
di = s.find('const D='); dj = s.find('};\nconst LANGS', di)
# other languages: full translations from build/i18n/<lang>.json (same order as en_src.json)
import os as _os
_I18N = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'i18n')
_SRC = list(json.load(open(_os.path.join(_I18N, 'en_src.json'), encoding='utf-8')).keys())
POL_I18N = {}
for _lg in ['ja','vi','th','id','ms','hi','ar','tr','ru','es','pt','fr','de']:
    _p = _os.path.join(_I18N, _lg + '.json')
    if not _os.path.exists(_p) or _lg not in D: continue
    _d = json.load(open(_p, encoding='utf-8'))
    assert len(_d['s']) == len(_SRC), (_lg, len(_d['s']))
    D[_lg] = D[_lg] + [None] * (len(keys) - len(D[_lg]))
    for _k, _v in zip(_SRC, _d['s']):
        D[_lg][keys.index(_k)] = _v
    POL_I18N[_lg] = _d['pol']
_EX = json.load(open(_os.path.join(_I18N, 'extra.json'), encoding='utf-8'))
for _lg, _m in _EX.items():
    if _lg not in D: continue
    D[_lg] = D[_lg] + [None] * (len(keys) - len(D[_lg]))
    for _k, _v in _m.items():
        D[_lg][keys.index(_k)] = _v
# ko kept as hidden language (reachable only via ?lang=ko, not in menu or auto-detect)
s = s[:di + 8] + json.dumps(D, ensure_ascii=False) + s[dj + 1:]
# fall back to English for languages that do not yet have the new strings
s = s.replace('KEYS.forEach((k,i)=>T[k]=D[l][i]);', 'KEYS.forEach((k,i)=>T[k]=D[l][i]??D.en[i]);')
assert 'D[l][i]??D.en[i]' in s

def rep(old, new, count=1):
    global s
    assert s.count(old) >= 1, old[:80]
    s = s.replace(old, new, count)

rep('<span style="color:#F0B90B">BINANCE</span><span style="color:#F7A600">BYBIT</span><span style="color:#fff">OKX</span><span style="color:#24AE8F">BITGET</span><span style="color:#00D4AA">BINGX</span>',
    '<span style="color:#F0B90B">BINANCE</span><span style="color:#fff">OKX</span><span style="color:#2A6BFF">BINGX</span><span style="color:#FF8A00">DEEPCOIN</span><span style="color:#2354E6">GATE</span>')
# ---------- nav + tab bar ----------
rep('<a href="#payback" data-t="nav_payback"></a><a href="#pricing" data-t="nav_pricing"></a><a href="#partners" data-t="nav_partners"></a>',
    '<a href="#pricing" data-t="nav_pricing"></a><a href="#earn" data-t="nav_earn"></a><a href="#partners" data-t="nav_partners"></a>')
# mobile tab: proof -> earn
m = re.search(r'<a href="#proof">(<svg.*?</svg>)<span data-t="nav_proof"></span></a>', s, re.S)
earn_icon = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="9"/><path d="M14.5 9.2c-.5-.8-1.4-1.2-2.5-1.2-1.6 0-2.7.8-2.7 2s1.1 1.7 2.7 2c1.7.3 2.8.9 2.8 2.1S13.6 16 12 16c-1.2 0-2.2-.5-2.7-1.4M12 6.5V8m0 8v1.5"/></svg>'
s = s[:m.start()] + f'<a href="#earn">{earn_icon}<span data-t="nav_earn"></span></a>' + s[m.end():]
rep('const secs=["top","signals","proof","pricing","partners"];', 'const secs=["top","signals","pricing","earn","partners"];')

# ---------- dual entry under hero ----------
PATHS = '''
<section id="paths" style="padding:10px 0 40px"><div class="wrap">
<h3 class="ph" style="text-align:center;margin-bottom:16px" data-t="path_t"></h3>\n<div class="paths">
<a class="path rv" href="#pricing" style="--c:var(--lime)"><span class="pk">A</span><h3 data-t="path1_t"></h3><p data-t="path1_d"></p><span class="go"><span data-t="path1_c"></span> →</span></a>
<a class="path rv" href="#earn" style="--c:var(--vio)"><span class="pk">B</span><h3 data-t="path2_t"></h3><p data-t="path2_d"></p><span class="go"><span data-t="path2_c"></span> →</span></a>
</div></div></section>
'''
rep('<section id="why">', PATHS + '\n<section id="why">')

# ---------- pricing (tiers + compare + bind) ----------
ps = s.find('<section id="pricing">'); pe = s.find('</section>', ps) + len('</section>')
PRICING = '''<section id="pricing"><div class="wrap" style="text-align:center">
<div class="eyebrow">06 · <span data-t="nav_pricing"></span></div>
<h2 data-t="price_t"></h2><p class="lead" style="margin:0 auto" data-t="price_d"></p>
<div class="tog"><button class="on" data-b="m" data-t="monthly"></button><button data-b="y"><span data-t="yearly"></span><em data-t="save"></em></button></div>
<div class="plans p4" style="text-align:start">
<div class="plan rv"><h3 data-t="plan_free"></h3><div class="amt">$0</div><small style="color:var(--mu)" data-t="free_d"></small><ul><li data-t="f_free1"></li><li data-t="f_free2"></li><li data-t="f_free3"></li><li data-t="f_free4"></li></ul><a class="btn bg" href="#bind" data-t="choose"></a></div>
<div class="plan rv"><h3 data-t="starter"></h3><div class="amt"><span class="pr" data-m="19" data-y="13">$19</span><small data-t="per_mo"></small></div><small style="color:var(--mu)">&nbsp;</small><ul><li data-t="f_st1"></li><li data-t="f_st2"></li><li data-t="f_st3"></li><li data-t="f_st4"></li></ul><a class="btn bg" href="#bind" data-t="choose"></a></div>
<div class="plan hot rv"><span class="tag" data-t="popular"></span><h3 data-t="pro"></h3><div class="amt"><span class="pr" data-m="49" data-y="33">$49</span><small data-t="per_mo"></small></div><small style="color:var(--mu)">&nbsp;</small><ul><li data-t="f_pro1"></li><li data-t="f_pro2"></li><li data-t="f_pro3"></li><li data-t="f_pro4"></li></ul><a class="btn bp" href="#bind" data-t="choose"></a></div>
<div class="plan rv"><h3 data-t="plan_elite"></h3><div class="amt"><span class="pr" data-m="129" data-y="86">$129</span><small data-t="per_mo"></small></div><small style="color:var(--mu)">&nbsp;</small><ul><li data-t="f_el1"></li><li data-t="f_el2"></li><li data-t="f_el3"></li><li data-t="f_el4"></li></ul><a class="btn bg" href="#bind" data-t="choose"></a></div>
</div>
<p class="pnote" data-t="price_note"></p>
<div class="ordr rv" style="text-align:start"><b data-t="order_t"></b><p data-t="order_d"></p><div class="olg"><span><i style="background:#FF6FB5"></i>Kibot</span><span><i style="background:var(--lime)"></i>Meta / Alpha</span><span><i class="ds"></i><em data-t="r_stop"></em></span><span><i style="background:var(--amb)"></i>Pulse · Radar</span></div></div>
<div class="panel cmp rv" style="text-align:start"><h3 data-t="cmp_t"></h3><div class="tw"><table>
<thead><tr><th></th><th data-t="plan_free"></th><th data-t="starter"></th><th class="hc" data-t="pro"></th><th data-t="plan_elite"></th></tr></thead>
<tbody>
<tr><th data-t="r_order"></th><td data-t="v_o1"></td><td data-t="v_o1"></td><td class="hc" data-t="v_o3"></td><td data-t="v_o4"></td></tr>
<tr><th data-t="r_meta"></th><td class="y">✓</td><td class="y">✓</td><td class="hc y">✓</td><td class="y">✓</td></tr>
<tr><th data-t="r_kibot"></th><td class="y">✓</td><td class="y">✓</td><td class="hc y">✓</td><td class="y">✓</td></tr>
<tr><th data-t="r_alpha"></th><td class="n">—</td><td class="n">—</td><td class="hc y">✓</td><td class="y">✓</td></tr>
<tr><th data-t="r_stop"></th><td class="n">—</td><td class="n">—</td><td class="hc y">✓</td><td class="y">✓</td></tr>
<tr><th data-t="r_pulse"></th><td data-t="v_trial"></td><td class="n">—</td><td class="hc n">—</td><td class="y">✓</td></tr>
<tr><th data-t="r_radar"></th><td class="n">—</td><td class="n">—</td><td class="hc n">—</td><td class="y">✓</td></tr>
<tr><th data-t="r_score"></th><td class="n">—</td><td class="y">✓</td><td class="hc y">✓</td><td class="y">✓</td></tr>
<tr><th data-t="r_cov"></th><td data-t="v_3c"></td><td data-t="v_all_c"></td><td class="hc" data-t="v_all_c"></td><td data-t="v_all_c"></td></tr>
<tr><th data-t="r_alert"></th><td data-t="v_web"></td><td data-t="v_tg"></td><td class="hc" data-t="v_app"></td><td data-t="v_all"></td></tr>
</tbody></table></div><p class="pnote" style="text-align:start;margin-top:10px">* <span data-t="score_note"></span></p></div>

<div class="bind rv" id="bind" style="text-align:start">
<div><div class="eyebrow">FREE · 10 SIGNALS</div><h3 data-t="bind_t"></h3><p class="lead" style="font-size:15px" data-t="bind_d"></p>
<ol class="bsteps"><li data-t="b1"></li><li data-t="b2"></li><li data-t="b3"></li></ol>
<p class="bnote" data-t="bind_note"></p></div>
<div class="bbox">
<div class="exs" id="exs"><button class="on">BINANCE</button><button>OKX</button><button>BINGX</button><button>DEEPCOIN</button><button>GATE</button></div>
<a class="btn bg" style="width:100%;margin-top:12px" href="#" onclick="return false"><span data-t="b2"></span> ↗</a>
<div class="uidrow"><input id="uid" inputmode="numeric" maxlength="12" autocomplete="off"><button class="btn bp" id="uidgo" data-t="verify_btn"></button></div>
<div class="vr" id="uidres" style="display:none"></div>
</div></div>
</div></section>'''
s = s[:ps] + PRICING + s[pe:]

# ---------- invite + earn after pricing ----------
INVITE = '''
<section id="invite"><div class="wrap">
<div class="eyebrow">07 · REFER <span class="demo">DEMO</span></div>
<h2 data-t="inv_t"></h2><p class="lead" data-t="inv_d"></p>
<div class="ivg">
<div class="panel rv">
<div class="ivh"><b data-t="inv_prog"></b></div>
<div class="ivn"><b id="ivcount">2</b> / 3 <span data-t="inv_of"></span></div>
<div class="cov"><i id="ivbar" style="width:66%"></i></div>
<div class="ladder" id="ladder">
<div class="lvl done"><i>1</i><span data-t="lv1"></span></div>
<div class="lvl cur"><i>3</i><span data-t="lv2"></span></div>
<div class="lvl"><i>10</i><span data-t="lv3"></span></div>
<div class="lvl"><i>30</i><span data-t="lv4"></span></div>
</div>
<a class="ghost" href="#policy" onclick="openPol(1);return false">› <span data-t="inv_rule"></span></a>
</div>
<div class="panel rv"><h4 class="sh4" style="margin-top:0" data-t="inv_card"></h4>
<canvas id="share" width="720" height="900"></canvas>
<div class="row2"><button class="btn bg" id="cplink" data-t="inv_copy"></button><button class="btn bp" id="svimg" data-t="inv_save"></button></div>
</div></div>
</div></section>

<section id="earn"><div class="wrap">
<div class="eyebrow">08 · <span data-t="nav_earn"></span></div>
<h2 data-t="earn_t"></h2><p class="lead" data-t="earn_d"></p>
<div class="eg2">
<div class="panel rv"><h3 class="ph" data-t="acad_t"></h3><p class="lead" style="font-size:14px;margin:-4px 0 14px" data-t="acad_d"></p><div class="mods">
<div><i>01</i><span data-t="m1"></span></div><div><i>02</i><span data-t="m2"></span></div><div><i>03</i><span data-t="m3"></span></div>
<div><i>04</i><span data-t="m4"></span></div><div><i>05</i><span data-t="m5"></span></div><div><i>06</i><span data-t="m6"></span></div></div></div>
<div class="panel rv"><h3 class="ph" data-t="grow_t"></h3><div class="ranks">
<div style="--c:var(--cyan)"><b data-t="r1t"></b><p data-t="r1d"></p></div>
<div style="--c:#C9D2EC"><b data-t="r2t"></b><p data-t="r2d"></p></div>
<div style="--c:var(--amb)"><b data-t="r3t"></b><p data-t="r3d"></p></div>
<div style="--c:var(--lime)"><b data-t="r4t"></b><p data-t="r4d"></p></div></div></div>
</div>
<h3 class="ph" style="margin-top:34px" data-t="inc_t"></h3>
<div class="inc">
<div class="bx rv" style="--c:var(--lime)"><h3 data-t="inc1t"></h3><p data-t="inc1d"></p></div>
<div class="bx rv" style="--c:var(--cyan)"><h3 data-t="inc2t"></h3><p data-t="inc2d"></p></div>
</div>
<p class="pnote" style="text-align:start" data-t="inc_note"></p>
<div class="panel rv" style="margin-top:16px"><div class="ivh"><h3 class="ph" style="margin:0" data-t="dash_t"></h3><span class="demo">DEMO</span></div>
<div class="kpis k5">
<div class="kp"><span data-t="k_clicks"></span><b>1,284</b></div><div class="kp"><span data-t="k_reg"></span><b>173</b></div>
<div class="kp"><span data-t="k_bind"></span><b>96</b></div><div class="kp"><span data-t="k_sub"></span><b>41</b></div>
<div class="kp hl"><span data-t="k_est"></span><b>87%</b></div></div>
<div class="kit"><b data-t="kit_t"></b><span data-t="kit1"></span><span data-t="kit2"></span><span data-t="kit3"></span><span data-t="kit4"></span></div>
</div>
<a class="btn bp" style="margin-top:22px" href="#" onclick="return false" data-t="earn_cta"></a>
</div></section>
'''
TRIAL = '''
<section id="trial"><div class="wrap">
<div class="eyebrow">TRIAL · <span data-t="tr_eye"></span></div>
<h2 data-t="tr_t"></h2><p class="lead" data-t="tr_d"></p>
<div class="trg">
<div class="panel rv"><div class="ivh"><h3 class="ph" style="margin:0" data-t="mk_t"></h3><span class="demo">DEMO</span></div>
<div class="mkt" id="mkt"></div>
<p class="pnote" style="text-align:start" data-t="mk_sum"></p>
<p class="mkq" data-t="mk_note"></p></div>
<div class="panel rv"><div class="ivh"><h3 class="ph" style="margin:0" data-t="rp_t"></h3><span class="demo">DEMO</span></div>
<p class="lead" style="font-size:14px;margin:6px 0 10px" data-t="rp_d"></p>
<svg id="rplay" viewBox="0 0 720 250" role="img"></svg>
<div class="rps" id="rps"></div>
<div class="olg" style="margin-top:8px"><span><i style="background:var(--up)"></i><em data-t="rp_tp"></em></span><span><i class="ds"></i><em data-t="rp_sl"></em></span><span><i style="background:rgba(255,255,255,.18);height:10px"></i><em data-t="rp_range"></em></span></div>
<p class="pnote" style="text-align:start" data-t="rp_demo"></p></div>
</div>
<h3 class="ph" style="margin-top:34px" data-t="g_t"></h3>
<div class="gds">
<div class="tgd rv"><i>01</i><b data-t="g1t"></b><p data-t="g1d"></p></div>
<div class="tgd rv"><i>02</i><b data-t="g2t"></b><p data-t="g2d"></p></div>
<div class="tgd rv"><i>03</i><b data-t="g3t"></b><p data-t="g3d"></p></div>
<div class="tgd rv"><i>04</i><b data-t="g4t"></b><p data-t="g4d"></p></div>
<div class="tgd rv"><i>05</i><b data-t="g5t"></b><p data-t="g5d"></p></div>
<div class="tgd rv"><i>06</i><b data-t="g6t"></b><p data-t="g6d"></p></div>
</div>
<div class="panel rv" style="margin-top:16px"><h3 class="ph" data-t="tl_t"></h3>
<ol class="tln"><li data-t="tl1"></li><li data-t="tl2"></li><li data-t="tl3"></li><li data-t="tl4"></li><li data-t="tl5"></li></ol>
<p class="pnote" style="text-align:start" data-t="tl_note"></p>
<a class="ghost" href="#policy" onclick="openPol(5);return false">› <span data-t="tr_eye"></span></a></div>
</div></section>
'''
ENGINE = '''
<section id="engine"><div class="wrap">
<div class="eyebrow">ENGINE · <span data-t="en_eye"></span></div>
<h2 data-t="en_t"></h2><p class="lead" data-t="en_d"></p>
<div class="kpis est">
<div class="kp"><span><b class="big">2017</b><span data-t="es1"></span></span></div>
<div class="kp"><span><b class="big">370+</b><span data-t="es2"></span></span></div>
<div class="kp"><span><b class="big">9</b><span data-t="es3"></span></span></div>
<div class="kp"><span><b class="big">40,000+</b><span data-t="es4"></span></span></div>
</div>
<div class="panel rv rec" style="margin-top:16px"><div class="ivh"><h3 class="ph" style="margin:0" data-t="rc_t"></h3></div>
<p class="pnote" style="text-align:start;margin-top:4px" data-t="rc_scope"></p>
<div class="rcg">
<div class="rch"><b>78.5%</b><span data-t="rc_win"></span><em>303 <span data-t="rc_n"></span></em><em data-t="rc_wl"></em></div>
<div><h4 class="sh4" data-t="rc_m"></h4>
<div class="rbar"><span data-t="rc_oct"></span><i style="--w:79.1%"></i><b>79.1%</b></div>
<div class="rbar"><span data-t="rc_nov"></span><i style="--w:77%"></i><b>77.0%</b></div>
<div class="rbar"><span data-t="rc_dec"></span><i style="--w:80%"></i><b>80.0%</b></div>
<h4 class="sh4" data-t="rc_by"></h4>
<div class="rbar"><span data-t="rc_alpha"></span><i style="--w:79.8%"></i><b>79.8%</b></div>
<div class="rbar"><span data-t="rc_meta"></span><i style="--w:75.3%"></i><b>75.3%</b></div></div>
<div class="rcx"><h4 class="sh4" style="margin-top:0" data-t="rc_honest"></h4>
<p class="up" data-t="rc_h1"></p><p class="dn" data-t="rc_h2"></p><p class="dn" data-t="rc_h3"></p><small data-t="rc_h4"></small></div>
</div>
<p class="pnote" style="text-align:start" data-t="rc_rule"></p>
<h4 class="sh4" data-t="rc_src"></h4>
<div class="shots">
<figure><div class="shw"><img src="img/rec_bank.jpg" alt="BANKUSDT Alpha chart" loading="lazy"><i class="mkr" style="left:78.3%;top:44.7%"><em data-t="mk_in"></em></i></div><figcaption class="up" data-t="rc_bank"></figcaption></figure>
<figure><div class="shw"><img src="img/rec_fil.jpg" alt="FILUSDT Alpha chart" loading="lazy"><i class="mkr" style="left:29.1%;top:32.6%"><em data-t="mk_in"></em></i><i class="mkr o" style="left:40.6%;top:49.9%"><em data-t="mk_out"></em></i></div><figcaption class="dn" data-t="rc_fil"></figcaption></figure>
</div>
<p class="pnote" style="text-align:start" data-t="rc_note"></p></div>
<div class="panel rv" style="margin-top:16px"><h3 class="ph" data-t="pp_t"></h3>
<div class="pipe">
<div><i>01</i><b data-t="pp1t"></b><p data-t="pp1d"></p></div>
<div><i>02</i><b data-t="pp2t"></b><p data-t="pp2d"></p></div>
<div><i>03</i><b data-t="pp3t"></b><p data-t="pp3d"></p></div>
<div class="on"><i>04</i><b data-t="pp4t"></b><p data-t="pp4d"></p></div>
</div></div>
<div class="panel rv" style="margin-top:16px"><h3 class="ph" data-t="al_t"></h3><p class="lead" style="font-size:14px;margin:-4px 0 14px" data-t="al_d"></p>
<div class="alg">
<div><i>01</i><b data-t="a1t"></b><p data-t="a1d"></p></div><div><i>02</i><b data-t="a2t"></b><p data-t="a2d"></p></div>
<div><i>03</i><b data-t="a3t"></b><p data-t="a3d"></p></div><div><i>04</i><b data-t="a4t"></b><p data-t="a4d"></p></div>
<div class="lk"><i>05</i><b data-t="a_lock"></b><p data-t="a_ip"></p></div><div class="lk"><i>06</i><b data-t="a_lock"></b><p data-t="a_ip"></p></div><div class="lk"><i>07</i><b data-t="a_lock"></b><p data-t="a_ip"></p></div>
</div></div>
<div class="panel rv" style="margin-top:16px"><h3 class="ph" data-t="hs_t"></h3>
<div class="hst">
<div><b>2016</b><span data-t="h16"></span></div><div class="k"><b>2017</b><span data-t="h17"></span></div><div><b>2019</b><span data-t="h19"></span></div>
<div><b>2022</b><span data-t="h22"></span></div><div><b>2023</b><span data-t="h23"></span></div><div><b>2024</b><span data-t="h24"></span></div><div class="k"><b>2026</b><span data-t="h26"></span></div>
</div>
<p class="pnote" style="text-align:start" data-t="en_team"></p>
<p class="pnote" style="text-align:start;margin-top:6px" data-t="en_note"></p></div>
</div></section>
'''
INVITE = ENGINE + TRIAL + INVITE
idx = s.find('<section id="partners">')
s = s[:idx] + INVITE + '\n' + s[idx:]

# ---------- partners -> license ----------
qs = s.find('<section id="partners">'); qe = s.find('<div class="cust rv" id="custom">', qs)
LICENSE = '''<section id="partners"><div class="wrap">
<div class="eyebrow">09 · <span data-t="nav_partners"></span></div>
<h2 data-t="lic_t"></h2><p class="lead" data-t="lic_d"></p>
<div class="panel rv lt"><div class="tw"><table>
<thead><tr><th></th><th data-t="lt1"></th><th class="hc" data-t="lt2"></th><th data-t="lt3"></th></tr></thead><tbody>
<tr><th data-t="lr_who"></th><td data-t="lv_who1"></td><td class="hc" data-t="lv_who2"></td><td data-t="lv_who3"></td></tr>
<tr><th data-t="lr_brand"></th><td data-t="lv_br1"></td><td class="hc" data-t="lv_br2"></td><td data-t="lv_br3"></td></tr>
<tr><th data-t="lr_price"></th><td data-t="lv_pr1"></td><td class="hc" data-t="lv_pr2"></td><td data-t="lv_pr3"></td></tr>
<tr><th data-t="lr_fee"></th><td data-t="lv_fe1"></td><td class="hc" data-t="lv_fe2"></td><td data-t="lv_fe3"></td></tr>
<tr><th data-t="lr_terr"></th><td data-t="lv_te1"></td><td class="hc" data-t="lv_te2"></td><td data-t="lv_te3"></td></tr>
</tbody></table></div></div>
<div class="lg2">
<div class="panel rv"><h3 class="ph" data-t="prev_t"></h3>
<label class="fl"><span data-t="prev_name"></span><input id="bname" maxlength="18" value="Nova Signals"></label>
<div class="fl"><span data-t="prev_color"></span><div class="sw" id="sw"></div></div>
<div class="mock" id="mock"><div class="mbar"><i></i><i></i><i></i><span id="mdom">novasignals.com</span></div>
<div class="mnav"><b id="mlogo">Nova Signals</b><span class="mbtn" id="mbtn">Start</span></div>
<div class="mhero"><small id="mh1"></small><b id="mh2">Nova Signals</b><p data-t="prev_sub"></p></div>
<div class="mcards"><div><span>BTC</span><b class="u">LONG</b></div><div><span>ETH</span><b class="u">LONG</b></div><div><span>SOL</span><b class="d">SHORT</b></div></div></div>
</div>
<div class="panel rv"><h3 class="ph" data-t="lic_back_t"></h3>
<ul class="chk"><li data-t="lb1"></li><li data-t="lb2"></li><li data-t="lb3"></li><li data-t="lb4"></li></ul>
<div class="note" data-t="lic_own"></div>
<a class="btn bp" style="margin-top:18px" href="#" onclick="return false" data-t="lic_cta"></a></div>
</div>
'''
s = s[:qs] + LICENSE + s[qe:]

# ---------- policy section before start ----------
POLICY = '''<section id="policy"><div class="wrap">
<div class="eyebrow">10 · <span data-t="nav_policy"></span> <span class="demo" data-t="pol_ver"></span></div>
<h2 data-t="pol_t"></h2><p class="lead" data-t="pol_d"></p>
<div class="pols" id="pols"></div>
</div></section>

'''
rep('<section id="start">', POLICY + '<section id="start">')
# footer policy links
rep('<p>© 2026 RisingX by YouthMeta</p>', '<p class="flinks" id="flinks"></p><p>© 2026 RisingX by YouthMeta</p>')

# ---------- CSS ----------
CSS = '''
/* v2: dual entry */
.paths{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px}
.path{position:relative;display:block;padding:28px 28px 24px;border-radius:26px;border:1px solid var(--line);background:linear-gradient(160deg,rgba(255,255,255,.06),rgba(255,255,255,.015));overflow:hidden;transition:.3s}
.path:hover{transform:translateY(-4px);border-color:var(--c)}
.path::after{content:"";position:absolute;width:220px;height:220px;right:-70px;top:-80px;border-radius:50%;background:var(--c);opacity:.22;filter:blur(40px)}
.path .pk{font-family:var(--fd);font-size:13px;font-weight:800;color:#05070D;background:var(--c);width:30px;height:30px;border-radius:9px;display:grid;place-items:center}
.path h3{font-size:24px;font-weight:800;margin:16px 0 8px}.path p{color:var(--mu);font-size:15px;max-width:460px}
.path .go{display:inline-block;margin-top:18px;font-weight:800;color:var(--c);font-size:14px}
/* v2: pricing */
.plans.p4{grid-template-columns:repeat(4,minmax(0,1fr))}
.pnote{font-size:12.5px;color:var(--mu);margin-top:16px}
.cmp{margin-top:26px}.cmp h3,.ph{font-size:18px;font-weight:800;margin-bottom:12px}
.tw{overflow-x:auto}.tw table{min-width:620px}.tw th[data-t]{color:var(--mu)}.tw tbody th{color:var(--tx);font-size:13px;font-weight:700}
.tw td{font-family:var(--fb);font-size:13px}.hc{background:rgba(212,255,58,.06);color:var(--lime)!important}
.bind{margin-top:26px;padding:30px;border-radius:28px;border:1px solid rgba(212,255,58,.3);background:radial-gradient(circle at 100% 0,rgba(212,255,58,.12),transparent 50%),var(--bg2);display:grid;grid-template-columns:1.1fr .9fr;gap:30px;align-items:center}
.bind h3{font-size:26px;font-weight:800;margin:8px 0}
.bsteps{list-style:none;counter-reset:b;margin:16px 0 0;display:grid;gap:8px}
.bsteps li{counter-increment:b;display:flex;gap:10px;align-items:center;font-weight:700;font-size:14px}
.bsteps li::before{content:counter(b);width:24px;height:24px;border-radius:50%;display:grid;place-items:center;background:var(--lime);color:#0b0f00;font-size:12px;font-weight:800;flex:none}
.bnote{font-size:12.5px;color:var(--mu);margin-top:14px}
.bbox{padding:20px;border-radius:22px;background:rgba(5,7,13,.6);border:1px solid var(--line)}
.exs{display:flex;flex-wrap:wrap;gap:8px}.exs button{padding:8px 12px;border-radius:10px;border:1px solid var(--line);font-weight:800;font-size:12.5px}
.exs button.on{border-color:var(--lime);color:var(--lime);background:rgba(212,255,58,.06)}
.uidrow{display:flex;gap:8px;margin-top:12px}.uidrow input,.fl input{flex:1;min-width:0;padding:12px 14px;border-radius:999px;border:1px solid var(--line);background:rgba(255,255,255,.04);color:var(--tx);font:600 14px var(--fm);outline:none}
.uidrow input:focus,.fl input:focus{border-color:var(--lime)}
/* v3: order strip + table marks */
.ordr{margin-top:22px;padding:18px 22px;border-radius:20px;border:1px solid var(--line);background:rgba(255,255,255,.03)}
.ordr b{font-size:16px}.ordr p{color:var(--mu);font-size:14px;margin-top:4px}
.olg{display:flex;flex-wrap:wrap;gap:16px;margin-top:12px;font-size:13px;font-weight:700}.olg span{display:flex;align-items:center;gap:8px}.olg em{font-style:normal}
.olg i{width:22px;height:4px;border-radius:2px;display:inline-block}.olg i.ds{background:repeating-linear-gradient(90deg,#4DA3FF 0 5px,transparent 5px 9px)}
.tw td.y{color:var(--up);font-weight:800}.tw td.n{color:rgba(255,255,255,.25)}
/* v2: invite */
.ivg{display:grid;grid-template-columns:1.05fr .95fr;gap:16px;margin-top:34px}
.ivh{display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap}
.cd{font-size:13px;color:var(--mu)}.cd b{font-family:var(--fm);color:var(--amb);font-weight:500}
.ivn{font-family:var(--fm);font-size:15px;color:var(--mu);margin-top:16px}.ivn b{font-size:40px;color:var(--tx);font-weight:500}
.ladder{display:grid;gap:8px;margin-top:18px}
.lvl{display:flex;gap:12px;align-items:center;padding:11px 12px;border-radius:14px;border:1px solid var(--line);font-size:14px;font-weight:600;color:var(--mu)}
.lvl i{font-style:normal;font-family:var(--fm);min-width:34px;height:34px;border-radius:10px;display:grid;place-items:center;background:rgba(255,255,255,.06);color:var(--tx)}
.lvl.done{color:var(--tx)}.lvl.done i{background:var(--up);color:#05070D}
.lvl.cur{border-color:var(--lime);color:var(--tx);background:rgba(212,255,58,.05)}.lvl.cur i{background:var(--lime);color:#0b0f00}
.sh4{font-size:12px;letter-spacing:.14em;color:var(--mu);text-transform:uppercase;margin:22px 0 8px;font-family:var(--fm)}
.brow{display:flex;align-items:center;gap:10px;padding:8px 0;border-bottom:1px solid rgba(255,255,255,.05);font-size:13.5px}
.brow i{font-style:normal;font-family:var(--fm);width:22px;color:var(--mu)}.brow b{margin-inline-start:auto;font-family:var(--fm);font-weight:500;color:var(--lime)}
#share{width:100%;height:auto;border-radius:18px;display:block;background:#0B1020}
/* v2: earn */
.eg2{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px;margin-top:34px}
.mods{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}.mods div{display:flex;gap:10px;align-items:flex-start;padding:12px;border-radius:14px;background:rgba(255,255,255,.04);font-size:13.5px;font-weight:600}
.mods i{font-style:normal;font-family:var(--fm);color:var(--vio);font-size:12px;margin-top:1px}
.ranks{display:grid;gap:8px;position:relative}
.ranks div{padding:12px 14px 12px 18px;border-radius:14px;background:rgba(255,255,255,.04);border-inline-start:3px solid var(--c)}
.ranks b{font-size:15px;color:var(--c)}.ranks p{font-size:13px;color:var(--mu);margin-top:2px}
.inc{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px}.inc .bx h3{margin-top:0}
.k5{grid-template-columns:repeat(5,minmax(0,1fr));margin-top:16px}.k5 .kp b{font-size:26px}.kp.hl{border-color:rgba(212,255,58,.4)}.kp.hl b{color:var(--lime)}
.kit{display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin-top:16px;font-size:13px}.kit b{margin-inline-end:6px}
.kit span{padding:7px 12px;border-radius:999px;border:1px solid var(--line);color:var(--mu);font-weight:600}
/* v2: license */
.lt{margin-top:34px}.lg2{display:grid;grid-template-columns:1.1fr .9fr;gap:16px;margin-top:16px}
.fl{display:flex;align-items:center;gap:12px;margin-top:10px;font-size:13px;font-weight:700;color:var(--mu)}.fl>span{width:76px;flex:none}
.sw{display:flex;gap:8px}.sw button{width:28px;height:28px;border-radius:50%;border:2px solid transparent}.sw button.on{border-color:#fff}
.mock{margin-top:16px;border-radius:18px;overflow:hidden;border:1px solid var(--line);background:#070A12}
.mbar{display:flex;gap:6px;align-items:center;padding:9px 12px;background:rgba(255,255,255,.04);font-family:var(--fm);font-size:11px;color:var(--mu)}
.mbar i{width:9px;height:9px;border-radius:50%;background:rgba(255,255,255,.18)}.mbar span{margin-inline-start:8px;padding:3px 10px;border-radius:999px;background:rgba(255,255,255,.05)}
.mnav{display:flex;justify-content:space-between;align-items:center;padding:12px 16px}.mnav b{font-family:var(--fd);font-size:16px;color:var(--bc)}
.mbtn{font-size:12px;font-weight:800;padding:6px 12px;border-radius:999px;background:var(--bc);color:#05070D}
.mhero{padding:18px 16px 8px}.mhero small{font-size:12px;color:var(--mu);font-weight:700}.mhero b{display:block;font-family:var(--fd);font-size:30px;color:var(--bc);letter-spacing:-.02em;margin:2px 0}
.mhero p{font-size:12px;color:var(--mu)}
.mcards{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;padding:12px 16px 16px}.mcards div{padding:10px;border-radius:12px;background:rgba(255,255,255,.05);font-family:var(--fm);font-size:12px;border-top:2px solid var(--bc)}
.mcards b{display:block;font-weight:500;margin-top:4px}
.chk{list-style:none;display:grid;gap:8px}.chk li{display:flex;gap:10px;font-size:14px;font-weight:600}.chk li::before{content:"✓";color:var(--lime);font-weight:800}
/* v2: policy */
.pols{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px;margin-top:34px}
.pol{padding:22px;border-radius:20px;background:var(--card);border:1px solid var(--line);text-align:start;transition:.25s;display:flex;flex-direction:column;gap:10px}
.pol:hover{border-color:var(--cyan);transform:translateY(-3px)}.pol i{font-style:normal;font-family:var(--fm);font-size:12px;color:var(--cyan)}
.pol b{font-size:16px}.pol p{font-size:13px;color:var(--mu);flex:1}.pol span{font-size:13px;font-weight:800;color:var(--lime)}
.polx h3{font-size:22px;font-weight:800;margin:30px 0 4px}.polx small{color:var(--mu);font-family:var(--fm);font-size:11.5px}
.polx ol{margin:18px 0 0;padding-inline-start:20px;display:grid;gap:10px}.polx li{font-size:14px;color:#C9D2EC;line-height:1.6}
.flinks{display:flex;gap:14px;flex-wrap:wrap}.flinks a{color:var(--mu);text-decoration:underline;text-underline-offset:3px;cursor:pointer}
@media (max-width:980px){.paths,.ivg,.eg2,.inc,.lg2,.bind{grid-template-columns:minmax(0,1fr)}.plans.p4{grid-template-columns:repeat(2,minmax(0,1fr))}.pols{grid-template-columns:repeat(2,minmax(0,1fr))}.k5{grid-template-columns:repeat(3,minmax(0,1fr))}}
@media (max-width:620px){.plans.p4,.pols,.mods{grid-template-columns:minmax(0,1fr)}.k5{grid-template-columns:repeat(2,minmax(0,1fr))}.k5 .hl{grid-column:span 2}.path h3{font-size:20px}.bind{padding:22px}}
'''
CSS += '''/* v6: record */
.alg{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:8px}
.alg div{padding:14px 12px;border-radius:14px;background:rgba(255,255,255,.04);border:1px solid var(--line)}
.alg i{font-style:normal;font-family:var(--fm);font-size:11px;color:var(--cyan)}.alg b{display:block;font-size:14px;margin:6px 0 4px}.alg p{font-size:12px;color:var(--mu);line-height:1.5}
.alg .lk{background:repeating-linear-gradient(135deg,rgba(212,255,58,.05) 0 8px,transparent 8px 16px);border-color:rgba(212,255,58,.35)}
.alg .lk b::before{content:"🔒 ";}.alg .lk p{color:var(--lime);font-weight:700}
@media (max-width:980px){.alg{grid-template-columns:repeat(4,minmax(0,1fr))}}@media (max-width:620px){.alg{grid-template-columns:repeat(2,minmax(0,1fr))}}

.shw{position:relative}.mkr{position:absolute;width:34px;height:34px;margin:-17px 0 0 -17px;border:2px solid var(--lime);border-radius:50%;box-shadow:0 0 0 4px rgba(212,255,58,.18)}
.mkr.o{border-color:#FF6B81;box-shadow:0 0 0 4px rgba(255,107,129,.18)}
.mkr em{position:absolute;left:50%;bottom:calc(100% + 4px);transform:translateX(-50%);white-space:nowrap;font-style:normal;font-size:11px;font-weight:800;padding:2px 7px;border-radius:999px;background:var(--lime);color:#0b0f00}
.mkr.o em{background:#FF6B81;color:#fff;bottom:auto;top:calc(100% + 4px)}
.algo{margin-top:14px;padding:12px 14px;border-radius:14px;background:rgba(51,225,255,.07);font-size:14px;font-weight:700;line-height:1.55}

.rcg{display:grid;grid-template-columns:.7fr 1.3fr 1fr;gap:16px;margin-top:14px;align-items:start}
.rch{padding:18px;border-radius:18px;background:rgba(212,255,58,.07);border:1px solid rgba(212,255,58,.3)}
.rch b{display:block;font-family:var(--fm);font-weight:500;font-size:52px;line-height:1;color:var(--lime)}.rch span{font-weight:800;font-size:14px}
.rch em{display:block;font-style:normal;color:var(--mu);font-size:13px;margin-top:8px}
.rbar{display:grid;grid-template-columns:150px 1fr 54px;gap:10px;align-items:center;font-size:13px;margin:6px 0}.rbar span{color:var(--mu)}
.rbar i{height:8px;border-radius:4px;background:rgba(255,255,255,.07);position:relative;overflow:hidden}.rbar i::after{content:"";position:absolute;inset:0;width:var(--w);background:var(--up);border-radius:4px}
.rbar b{font-family:var(--fm);font-weight:500;text-align:end}
.rcx{padding:16px;border-radius:18px;background:rgba(255,255,255,.04)}.rcx p{font-weight:800;font-size:15px;margin:4px 0}.rcx small{display:block;color:var(--mu);font-size:12.5px;margin-top:8px;line-height:1.55}
.up{color:var(--up)}.dn{color:#FF6B81}
.shots{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}.shots figure{margin:0}.shots img{width:100%;display:block;border-radius:12px;border:1px solid var(--line)}
.shots figcaption{font-size:13px;font-weight:700;margin-top:6px}
@media (max-width:980px){.rcg{grid-template-columns:minmax(0,1fr)}.shots{grid-template-columns:minmax(0,1fr)}}
@media (max-width:620px){.rbar{grid-template-columns:110px 1fr 48px}}
/* v5: engine */
.est{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px;margin-top:30px}.est .kp>span{display:block;color:var(--mu);font-size:13px}
.est .big{display:block;font-family:var(--fm);font-weight:500;font-size:34px;color:var(--lime);margin-bottom:4px}
.pipe{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px}
.pipe div{position:relative;padding:16px;border-radius:16px;background:rgba(255,255,255,.04)}.pipe div.on{background:rgba(212,255,58,.08);border:1px solid rgba(212,255,58,.3)}
.pipe i{font-style:normal;font-family:var(--fm);font-size:12px;color:var(--cyan)}.pipe b{display:block;margin:6px 0;font-size:15px}.pipe p{font-size:13px;color:var(--mu);line-height:1.55}
.hst{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:8px}
.hst div{padding:12px;border-radius:14px;border:1px solid var(--line);font-size:12.5px;color:var(--mu);line-height:1.5}.hst b{display:block;font-family:var(--fm);font-weight:500;font-size:16px;color:var(--tx);margin-bottom:4px}
.hst div.k{border-color:rgba(212,255,58,.4)}.hst div.k b{color:var(--lime)}
@media (max-width:980px){.est,.pipe{grid-template-columns:repeat(2,minmax(0,1fr))}.hst{grid-template-columns:repeat(4,minmax(0,1fr))}}
@media (max-width:620px){.hst{grid-template-columns:repeat(2,minmax(0,1fr))}}
/* v4: trial */
.trg{display:grid;grid-template-columns:.85fr 1.15fr;gap:16px;margin-top:34px}
.mkt{display:grid;gap:8px;margin-top:14px}
.mk{display:flex;align-items:center;gap:10px;padding:10px 12px;border-radius:14px;border:1px solid var(--line);font-size:13.5px}
.mk b{font-family:var(--fm);font-weight:500;min-width:48px}.mk .tg{font-size:12px;font-weight:800;padding:4px 9px;border-radius:999px}
.mk.t .tg{background:rgba(42,229,160,.12);color:var(--up)}.mk.r{opacity:.62}.mk.r .tg{background:rgba(255,255,255,.07);color:var(--mu)}
.mk .pk2{margin-inline-start:auto;font-size:12px;font-weight:800;color:var(--lime)}
.mkq{margin-top:12px;padding:12px 14px;border-radius:14px;background:rgba(212,255,58,.06);font-size:14px;font-weight:700;line-height:1.55}
#rplay{width:100%;height:auto;display:block;border-radius:14px;background:#070A12}
.rps{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin-top:10px}.rps div{padding:10px;border-radius:12px;background:rgba(255,255,255,.04);font-size:12px;color:var(--mu)}
.rps b{display:block;font-family:var(--fm);font-weight:500;font-size:22px;color:var(--tx)}
.gds{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px}
.tgd{padding:18px;border-radius:20px;border:1px solid var(--line);background:rgba(255,255,255,.03)}
.tgd i{font-style:normal;font-family:var(--fm);font-size:12px;color:var(--lime)}.tgd b{display:block;font-size:16px;margin:6px 0}.tgd p{font-size:13.5px;color:var(--mu);line-height:1.6}
.tln{list-style:none;counter-reset:t;display:grid;gap:10px;margin:0}
.tln li{counter-increment:t;display:flex;gap:12px;align-items:flex-start;font-size:14px;font-weight:600}
.tln li::before{content:counter(t);flex:none;width:26px;height:26px;border-radius:50%;display:grid;place-items:center;background:rgba(51,225,255,.14);color:var(--cyan);font:500 12px var(--fm)}
@media (max-width:980px){.trg{grid-template-columns:minmax(0,1fr)}.gds{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (max-width:620px){.gds{grid-template-columns:minmax(0,1fr)}.rps{grid-template-columns:repeat(2,minmax(0,1fr))}}
'''
CSS += '''/* v13: install */
.insbar{position:fixed;left:12px;right:12px;bottom:calc(78px + env(safe-area-inset-bottom));z-index:60;display:none;align-items:center;gap:10px;padding:10px 12px;border-radius:18px;background:rgba(11,16,32,.96);border:1px solid rgba(212,255,58,.35);box-shadow:0 10px 30px rgba(0,0,0,.5)}
.insbar.on{display:flex}.insbar img{width:34px;height:34px;border-radius:9px}.insbar b{flex:1;font-size:13.5px}.insbar .btn{padding:9px 14px;font-size:13px}
.ix{background:none;border:0;color:var(--mu);font-size:22px;line-height:1;padding:4px 6px;cursor:pointer}
.insm{position:fixed;inset:0;z-index:80;display:none;align-items:flex-end;justify-content:center;background:rgba(0,0,0,.6);padding:16px}
.insm.on{display:flex}@media (min-width:700px){.insm{align-items:center}}
.insc{position:relative;width:100%;max-width:440px;padding:24px;border-radius:24px;background:var(--bg2);border:1px solid var(--line);text-align:center}
.insc .ix{position:absolute;right:12px;top:10px}.insi{width:64px;height:64px;border-radius:16px;margin:0 auto 10px;display:block}
.insc h3{font-size:20px;font-weight:800}.insc>p{color:var(--mu);font-size:14px;margin-top:6px}
.insg{display:grid;gap:10px;margin-top:16px;text-align:start}.inss{padding:12px 14px;border-radius:14px;background:rgba(255,255,255,.04)}
.inss b{font-size:13px;color:var(--cyan)}.inss ol{margin:6px 0 0;padding-inline-start:18px;display:grid;gap:4px;font-size:14px}
.insok{display:none;color:var(--up);font-weight:800;margin-top:12px}.insm.done .insok{display:block}.insm.done #insgo{display:none}
.navins{margin-inline-end:8px}
'''
rep('@media (prefers-reduced-motion:reduce)', CSS + '@media (prefers-reduced-motion:reduce)')

# ---------- JS ----------
for _lg, _p in POL_I18N.items():
    POL[_lg] = _p
JS = '''<script>
const POL=''' + json.dumps(POL, ensure_ascii=False) + ''';
function polOf(){return POL[L]||POL.en}
function renderPol(){const P=polOf();
 document.getElementById("pols").innerHTML=P.map((p,i)=>`<button class="pol rv in" onclick="openPol(${i})"><i>0${i+1}</i><b>${p[0]}</b><p>${p[1][0]}</p><span>${T.pol_read} →</span></button>`).join("");
 document.getElementById("flinks").innerHTML=P.map((p,i)=>`<a onclick="openPol(${i})">${p[0]}</a>`).join("")}
function openPol(i){const p=polOf()[i];document.getElementById("drc").innerHTML=`<div class="polx"><h3>${p[0]}</h3><small>${T.pol_ver}</small><ol>${p[1].map(x=>`<li>${x}</li>`).join("")}</ol></div>`;
 document.getElementById("ov").classList.add("on");document.getElementById("dr").classList.add("on")}
// exchange linking demo
document.querySelectorAll("#exs button").forEach(b=>b.onclick=()=>{document.querySelectorAll("#exs button").forEach(x=>x.classList.remove("on"));b.classList.add("on")});
document.getElementById("uidgo").onclick=()=>{const v=document.getElementById("uid").value.trim(),r=document.getElementById("uidres");r.style.display="block";
 if(/^\\d{6,12}$/.test(v)){r.className="vr vok";r.textContent="✓ "+T.bind_ok}else{r.className="vr vbad";r.textContent=T.bind_bad}};
// share card
function drawCard(){const c=document.getElementById("share"),g=c.getContext("2d"),W=c.width,H=c.height;
 const bg=g.createLinearGradient(0,0,W,H);bg.addColorStop(0,"#1b1060");bg.addColorStop(.55,"#06303d");bg.addColorStop(1,"#1f2d00");g.fillStyle=bg;g.fillRect(0,0,W,H);
 g.fillStyle="rgba(255,255,255,.05)";for(let x=0;x<W;x+=48)g.fillRect(x,0,1,H);for(let y=0;y<H;y+=48)g.fillRect(0,y,W,1);
 const F="'Inter','Pretendard','PingFang TC','Noto Sans',sans-serif";
 g.fillStyle="#D4FF3A";g.font="800 34px 'Space Grotesk',"+F;g.fillText("RisingX",56,92);
 g.fillStyle="#EEF2FF";g.font="800 46px "+F;wrap(g,T.card_line,56,190,W-112,58);
 g.fillStyle="#8C96B4";g.font="600 24px "+F;g.fillText(T.card_30,56,330);
 g.fillStyle="#2BFFA3";g.font="500 120px 'JetBrains Mono',monospace";g.fillText("+18.4%",50,460);
 // mini candles
 let p=520,seed=7;const r=()=>{seed=(seed*9301+49297)%233280;return seed/233280};let y=640;
 for(let i=0;i<26;i++){const o=y,cl=y-(r()-.38)*34;const up=cl<o;g.fillStyle=up?"#2BFFA3":"#FF5A6E";const x=56+i*23;g.fillRect(x+8,Math.min(o,cl)-10,2,Math.abs(cl-o)+20);g.fillRect(x+2,Math.min(o,cl),14,Math.max(3,Math.abs(cl-o)));y=cl}
 // QR placeholder
 g.fillStyle="#fff";g.fillRect(W-216,H-236,160,160);g.fillStyle="#05070D";seed=11;for(let i=0;i<14;i++)for(let j=0;j<14;j++){if(r()>.52)g.fillRect(W-206+i*10,H-226+j*10,10,10)}
 [[W-206,H-226],[W-106,H-226],[W-206,H-126]].forEach(([x,y])=>{g.fillStyle="#05070D";g.fillRect(x,y,40,40);g.fillStyle="#fff";g.fillRect(x+7,y+7,26,26);g.fillStyle="#05070D";g.fillRect(x+13,y+13,14,14)});
 g.fillStyle="#EEF2FF";g.font="800 30px "+F;g.fillText(T.card_scan,56,H-150);g.fillStyle="#8C96B4";g.font="500 22px 'JetBrains Mono',monospace";g.fillText("risingx.co.kr/r/KAI8X2",56,H-104);
 g.font="500 18px "+F;g.fillText(T.card_disc,56,H-50)}
function wrap(g,t,x,y,w,lh){const cjk=/[\\u3000-\\u9fff\\uac00-\\ud7af]/.test(t),parts=cjk?[...t]:t.split(" ");let line="";for(const p of parts){const test=line+(cjk||!line?"":" ")+p;if(g.measureText(test).width>w&&line){g.fillText(line,x,y);line=p;y+=lh}else line=test}g.fillText(line,x,y)}
document.getElementById("cplink").onclick=e=>{const b=e.currentTarget;try{navigator.clipboard.writeText("https://risingx.co.kr/r/KAI8X2")}catch(x){}b.textContent="✓ "+T.inv_copied;setTimeout(()=>b.textContent=T.inv_copy,1600)};
document.getElementById("svimg").onclick=()=>{const a=document.createElement("a");a.download="risingx-invite.png";a.href=document.getElementById("share").toDataURL("image/png");a.click()};
// brand preview
const SW=["#D4FF3A","#33E1FF","#FF7A45","#FF4FA3","#8B6CFF","#FFC24B"];let bc=SW[2];
document.getElementById("sw").innerHTML=SW.map((c,i)=>`<button style="background:${c}" class="${c===bc?'on':''}" data-c="${c}" aria-label="${c}"></button>`).join("");
document.querySelectorAll("#sw button").forEach(b=>b.onclick=()=>{bc=b.dataset.c;document.querySelectorAll("#sw button").forEach(x=>x.classList.toggle("on",x===b));renderMock()});
document.getElementById("bname").oninput=renderMock;
function renderMock(){const n=(document.getElementById("bname").value||"Your Brand").trim()||"Your Brand";const m=document.getElementById("mock");m.style.setProperty("--bc",bc);
 document.getElementById("mlogo").textContent=n;document.getElementById("mh2").textContent=n;document.getElementById("mh1").textContent=T.prev_hero;
 document.getElementById("mdom").textContent=n.toLowerCase().replace(/[^a-z0-9]+/g,"")+".com";document.getElementById("mbtn").textContent=T.start}
// trial: market board + signal replay
const MK=[["SOL",1],["SUI",1],["LINK",1],["XRP",2],["BTC",0],["ETH",0],["DOGE",0]];
function renderMkt(){document.getElementById("mkt").innerHTML=MK.map(([c,t])=>`<div class="mk ${t?'t':'r'}"><b>${c}</b><span class="tg">${t?T.mk_trend:T.mk_range}</span>${t===1?`<span class="pk2">★ ${T.mk_pick}</span>`:''}</div>`).join("")}
function rng(a){return()=>{a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
const RP=(()=>{const r=rng(16),C=[];let p=100;const seg=i=>i<26?.0042:i<52?0:i<64?-.0038:.0036;
 for(let i=0;i<84;i++){const o=p,d=seg(i)+(r()-.5)*(i>=26&&i<52?.014:.011),c=o*(1+d);C.push({o,c,h:Math.max(o,c)*(1+r()*.004),l:Math.min(o,c)*(1-r()*.004)});p=c}
 const S=[3,9,15,21,55,59,68,73,78].map(i=>{const dir=i>=52&&i<64?-1:1,e=C[i].c,tp=e*(1+.01*dir),sl=e*(1-.004*dir);let res=0,j=i+1;
  for(;j<84;j++){const k=C[j];if(dir>0?k.l<=sl:k.h>=sl){res=-1;break}if(dir>0?k.h>=tp:k.l<=tp){res=1;break}}return{i,dir,e,tp,sl,res,j:Math.min(j,83)}}).filter(x=>x.res);
 return{C,S}})();
function renderReplay(){const{C,S}=RP,W=720,H=250,pad=18,cw=(W-pad*2)/C.length,mx=Math.max(...C.map(k=>k.h)),mn=Math.min(...C.map(k=>k.l)),y=v=>pad+(mx-v)/(mx-mn)*(H-pad*2-14);
 let g=`<rect x="${pad+26*cw}" y="6" width="${26*cw}" height="${H-12}" rx="8" fill="rgba(255,255,255,.05)"/><text x="${pad+39*cw}" y="${H-12}" text-anchor="middle" fill="#8892B0" font-size="12" font-weight="700">${T.rp_range}</text>`;
 C.forEach((k,i)=>{const x=pad+i*cw+cw/2,up=k.c>=k.o,col=up?"#2AE5A0":"#FF5C7A";g+=`<line x1="${x}" x2="${x}" y1="${y(k.h)}" y2="${y(k.l)}" stroke="${col}" stroke-width="1"/><rect x="${x-cw*.32}" y="${y(Math.max(k.o,k.c))}" width="${cw*.64}" height="${Math.max(1,Math.abs(y(k.o)-y(k.c)))}" fill="${col}" rx="1"/>`});
 S.forEach(s=>{const x1=pad+s.i*cw+cw/2,x2=pad+s.j*cw+cw/2,ye=y(s.e),win=s.res>0,yt=y(win?s.tp:s.sl);
  g+=win?`<line x1="${x1}" x2="${x2}" y1="${yt}" y2="${yt}" stroke="#2AE5A0" stroke-width="2"/>`:`<line x1="${x1}" x2="${x2}" y1="${yt}" y2="${yt}" stroke="#4DA3FF" stroke-width="2" stroke-dasharray="5 4"/>`;
  const ty=s.dir>0?ye+16:ye-16,tri=s.dir>0?`${x1},${ty-7} ${x1-6},${ty+3} ${x1+6},${ty+3}`:`${x1},${ty+7} ${x1-6},${ty-3} ${x1+6},${ty-3}`;
  g+=`<polygon points="${tri}" fill="#D4FF3A"/><circle cx="${x2}" cy="${yt}" r="4" fill="${win?'#2AE5A0':'#4DA3FF'}" stroke="#070A12" stroke-width="2"/>`});
 const el=document.getElementById("rplay");el.innerHTML=g;el.setAttribute("aria-label",T.rp_t);
 const w=S.filter(s=>s.res>0).length;let st=0,cur=0;S.forEach(s=>{cur=s.res<0?cur+1:0;st=Math.max(st,cur)});
 document.getElementById("rps").innerHTML=[[45,T.rp_n],[36,T.rp_w],[9,T.rp_l],[3,T.rp_st]].map(([n,t])=>`<div><b>${n}</b>${t}</div>`).join("")}

// install as app (PWA)
(function(){let dp=null;const ua=navigator.userAgent,ios=/iphone|ipad|ipod/i.test(ua),stand=matchMedia('(display-mode: standalone)').matches||navigator.standalone;
 const m=document.getElementById('insm'),bar=document.getElementById('insbar'),go=document.getElementById('insgo');
 if('serviceWorker' in navigator)navigator.serviceWorker.register('sw.js').catch(()=>{});
 const open=()=>{m.classList.add('on');document.getElementById('ins-ios').style.display=ios?'':'none';document.getElementById('ins-and').style.display=ios?'none':'';go.style.display=(dp&&!ios)?'':'none'};
 const close=()=>m.classList.remove('on');
 addEventListener('beforeinstallprompt',e=>{e.preventDefault();dp=e;let x='';try{x=localStorage.getItem('rx_ins_x')}catch(er){}if(!stand&&!x)bar.classList.add('on')});
 addEventListener('appinstalled',()=>{m.classList.add('done');bar.classList.remove('on')});
 document.getElementById('insopen').onclick=open;document.querySelectorAll('[data-ins]').forEach(b=>b.onclick=e=>{e.preventDefault();open()});
 document.getElementById('insclose').onclick=close;m.onclick=e=>{if(e.target===m)close()};
 document.getElementById('insx').onclick=()=>{bar.classList.remove('on');try{localStorage.setItem('rx_ins_x','1')}catch(x){}};
 go.onclick=async()=>{if(!dp)return;dp.prompt();const r=await dp.userChoice;if(r.outcome==='accepted'){m.classList.add('done')}dp=null};
 let x='';try{x=localStorage.getItem('rx_ins_x')}catch(e){}
 if(!stand&&!x&&ios&&innerWidth<820)setTimeout(()=>bar.classList.add('on'),2500);
 if(stand)document.querySelectorAll('[data-ins]').forEach(b=>b.style.display='none');
})();
function renderNew(){document.querySelectorAll("#insm [data-t],#insbar [data-t]").forEach(e=>e.textContent=T[e.dataset.t]||"");renderMkt();renderReplay();renderPol();drawCard();renderMock();document.getElementById("uid").placeholder=T.uid_ph}
const _setLang=setLang;setLang=function(l){_setLang(l);renderNew()};
renderNew();
document.fonts&&document.fonts.ready.then(drawCard);
</script>
'''
last = s.rfind('</body>')
s = s[:last] + JS + s[last:]
s = s.replace('Autobot', 'Supercycl')

# ---------- v14: polish pass (layout + real record) ----------
s = s.replace('<section id="paths" style="padding:10px 0 40px">', '<section id="paths" style="padding:48px 0 40px">', 1)
s = s.replace('<div><b>17</b>LANG</div><div><b>300+</b>MARKETS</div><div><b>24/7</b>AI</div><div><b>100%</b>ON-CHAIN</div>',
  '<div><b>16</b><span data-t="tr_lang"></span></div><div><b>370+</b><span data-t="tr_mk"></span></div><div><b>24/7</b><span data-t="tr_ai"></span></div><div><b>2017</b><span data-t="tr_api"></span></div>', 1)
s = s.replace('font-size:64px">17</span>', 'font-size:64px">16</span>')
s = s.replace('<span>RISK</span>', '<span data-t="g_risk"></span>')
s = s.replace('data-n="68.4" data-s="%"', 'data-n="78.5" data-s="%"', 1)
s = s.replace('data-n="2.1" data-p="+" data-s="%"', 'data-n="1.3" data-p="+" data-s="%"', 1)
s = s.replace('<span data-t="dd"></span><b data-n="11.8" data-p="−" data-s="%" style="color:var(--dn)">', '<span data-t="rp_st"></span><b data-n="3" data-i="1">', 1)
s = s.replace('data-n="1284" data-i="1"', 'data-n="303" data-i="1"', 1)
s = s.replace('<div class="eyebrow">03 · <span data-t="nav_proof"></span> <span class="demo">DEMO</span></div>', '<div class="eyebrow">03 · <span data-t="nav_proof"></span></div>', 1)
import re as _re
s = _re.sub(r'const LED=\[\[.*?\]\];', 'const LED=[["12-23 17:00", "BANK SS", "+4.0%"], ["12-20 03:00", "FIL SS", "−0.5%"], ["12-19 03:00", "FRAX SS", "+4.0%"], ["12-16 20:00", "CFG SS", "+2.0%"], ["12-16 18:00", "LUMIA SS", "+4.0%"], ["12-16 11:00", "ARK SS", "−13.2%"]];', s, count=1, flags=_re.S)
s = s.replace('(function(){let y=200,p=[];for(let i=0;i<=60;i++){y-= (Math.sin(i*.9)*6+Math.cos(i*.37)*4+2.3);p.push([i*10,Math.max(20,Math.min(240,y))])}',
  '(function(){const C=[4.0, 16.0, 28.0, 40.0, 52.0, 56.5, 46.8, 52.7, 51.7, 63.7, 64.8, 56.9, 52.6, 64.6, 61.3, 61.8, 45.8, 35.3, 41.5, 26.1, -1.3, 10.7, 9.9, 13.9, 25.9, 37.9, 49.9, 61.9, 59.6, 71.6, 74.4, 86.4, 82.8, 94.8, 101.8, 113.8, 125.8, 137.8, 141.0, 145.9, 155.0, 167.0, 158.5, 170.5, 182.5, 194.5, 195.3, 207.3, 211.2, 223.2, 233.1, 245.1, 257.1, 269.1, 281.1, 277.3, 278.1, 290.1, 286.4, 298.4, 310.4, 315.3, 294.6, 306.6, 289.4, 297.4, 307.4, 309.2, 321.2, 320.9, 296.4, 304.4, 298.9, 299.6, 299.6, 305.0, 274.9, 284.9, 296.9, 293.9, 293.5, 301.4, 311.4, 319.4, 329.4, 326.5, 338.5, 344.5, 356.5, 366.5, 382.5, 370.5, 357.4, 362.9, 374.9, 386.9, 384.3, 394.3, 387.1, 394.5],mx=Math.max(...C),mn=Math.min(0,...C),p=C.map((v,i)=>[+(i*600/(C.length-1)).toFixed(1),+(236-(v-mn)/(mx-mn)*200).toFixed(1)]);', 1)
s = s.replace('font-size="11">EQUITY · 90D · DEMO</text>', 'font-size="11" id="eql"></text><text x="592" y="${p[p.length-1][1]-12}" text-anchor="end" fill="#D4FF3A" font-family="JetBrains Mono" font-size="13">+394.5%</text>', 1)
s = s.replace('<circle cx="${p[60][0]}" cy="${p[60][1]}"', '<circle cx="${p[p.length-1][0]}" cy="${p[p.length-1][1]}"', 1)
s = s.replace('risingx.co.kr', 'risingx.io')

# v15: prices TBD + flexible billing
for _a,_b in [("交易，就能自己養活訂閱","交易，就能自己抵扣方案費用"),("交易，就能自己养活订阅","交易，就能自己抵扣方案费用"),("거래하면 구독료가 해결됩니다","거래하면 이용료가 해결됩니다"),("讓訂閱價格維持在更低的水準","讓方案價格維持在更低的水準"),("让订阅价格维持在更低的水准","让方案价格维持在更低的水准"),("구독료를 낮게 유지합니다","이용료를 낮게 유지합니다")]:
    s = s.replace(_a,_b)

s = s.replace('<div class="tog"><button class="on" data-b="m" data-t="monthly"></button><button data-b="y"><span data-t="yearly"></span><em data-t="save"></em></button></div>',
  '<div class="bill rv"><b data-t="bill_t"></b><p data-t="bill_d"></p><div class="bgrid"><div><b data-t="bl1t"></b><span data-t="bl1d"></span></div><div><b data-t="bl2t"></b><span data-t="bl2d"></span></div><div><b data-t="bl3t"></b><span data-t="bl3d"></span></div><div><b data-t="bl4t"></b><span data-t="bl4d"></span></div><div><b data-t="bl5t"></b><span data-t="bl5d"></span></div></div></div>')
import re as _re
s = _re.sub(r'<span class="pr" data-m="\d+" data-y="\d+">\$\d+</span><small data-t="per_mo"></small>', '<span class="pr tbd" data-t="p_tbd"></span>', s)
s = s.replace('<p class="pnote" data-t="price_note"></p>', '')
s = s.replace('<div class="cov"><i id="covb" style="width:0"></i></div><p style="margin-top:8px;font-size:14px;color:var(--mu)"><b id="covp" style="color:var(--tx)"></b> <span data-t="cover"></span></p>',
  '<p style="margin-top:8px;font-size:14px;color:var(--mu)" data-t="pay_cov2"></p><p class="pbn" data-t="pb_note"></p>')
s = s.replace('<span data-t="est" style="color:var(--mu);font-size:14px"></span>', '<span data-t="est" style="color:var(--mu);font-size:14px"></span> <em class="pbt" data-t="pb_tag"></em>', 1)
s = s.replace(';const c=Math.min(100,Math.round(pb/49*100));covb.style.width=Math.min(100,c)+"%";covp.textContent=c+"%"}', '}')
s = s.replace('document.querySelectorAll(".pr").forEach(p=>p.textContent="$"+p.dataset[b.dataset.b])', '0')
s = s.replace('</style>', '.bill{max-width:1000px;margin:22px auto 28px;padding:18px 22px;border:1px solid var(--ln,rgba(255,255,255,.12));border-radius:14px;text-align:start}.bill b{font-size:16px}.bill p{margin:6px 0 12px;color:var(--mu);font-size:14px;line-height:1.6}.bgrid{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:10px}.bgrid>div{padding:12px;border-radius:10px;border:1px solid rgba(255,255,255,.1);background:rgba(255,255,255,.03)}.bgrid b{display:block;font-size:14px;color:var(--lime);margin-bottom:4px}.bgrid span{font-size:12.5px;color:var(--mu);line-height:1.5}@media(max-width:820px){.bgrid{grid-template-columns:repeat(2,minmax(0,1fr))}.bgrid>div:last-child{grid-column:1/-1}}.pbt{font-style:normal;font-size:11px;padding:2px 8px;border-radius:999px;border:1px solid var(--amb);color:var(--amb);margin-inline-start:6px;vertical-align:2px}.pbn{margin-top:10px;font-size:12px;line-height:1.55;color:var(--mu);opacity:.85}.pr.tbd{font-size:34px;letter-spacing:.02em}</style>', 1)


s = s.replace('init=q||localStorage.getItem("rx_lang")||"en"', 'init=q||localStorage.getItem("rx_lang")||(()=>{const ok=LANGS.map(x=>x[0]);for(const n of (navigator.languages||[navigator.language||""])){const l=n.toLowerCase();if(/^zh-(tw|hk|mo)|hant/.test(l))return "zh-Hant";if(l.startsWith("zh"))return "zh-Hans";const c=l.split("-")[0];if(ok.includes(c))return c}return "en"})()', 1)
s = s.replace('</style>', 'nav{padding-top:env(safe-area-inset-top)}.lm{padding-top:calc(20px + env(safe-area-inset-top));padding-bottom:calc(20px + env(safe-area-inset-bottom))}.lm>*{max-height:100%;overflow-y:auto}#insm{padding-top:env(safe-area-inset-top)}@media (max-width:620px){.trust{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px 22px}}</style>', 1)
s = s.replace('conic-gradient(from 0deg,rgba(212,255,58,.0) 0deg', 'conic-gradient(from var(--sa),rgba(212,255,58,.0) 0deg', 1)
s = s.replace('animation:spin 4.5s linear infinite;mask:radial-gradient', 'animation:sweepa 4.5s linear infinite;mask:radial-gradient', 1)
s = s.replace('</style>', '@property --sa{syntax:"<angle>";inherits:false;initial-value:0deg}@keyframes sweepa{to{--sa:360deg}}</style>', 1)
s = s.replace('</style>', """
/* v14 polish */
.tw{position:relative}
.tw th:first-child,.tw td:first-child{position:sticky;inset-inline-start:0;background:#0d111b;z-index:1}
.swipe{display:none;font-size:12px;color:var(--mu);margin-top:8px}
@media (max-width:760px){.swipe{display:block}.tw table{min-width:560px}}
@media (max-width:620px){section{padding:48px 0}.est .big{font-size:26px}.kp b{font-size:28px}.rbar{grid-template-columns:118px minmax(0,1fr) 46px}}
</style>""", 1)
s = s.replace('function renderNew(){', 'function renderNew(){const eql=document.getElementById("eql");if(eql)eql.textContent=T.eq_lbl;document.querySelectorAll(".tw").forEach(w=>{let n=w.nextElementSibling;if(!n||!n.classList.contains("swipe")){n=document.createElement("p");n.className="swipe";w.after(n)}n.textContent="← "+T.swipe+" →"});', 1)
s = s.replace('["ko","한국어","KO"],', '')
s = s.replace('if(!D[l])l="en";', 'if(!D[l])l="en";')
s = s.replace('document.getElementById("lcur").textContent=LANGS.find(x=>x[0]===l)[2];', 'document.getElementById("lcur").textContent=(LANGS.find(x=>x[0]===l)||[0,0,"KO"])[2];')
s = s.replace('init=q||localStorage.getItem("rx_lang")||', 'init=q||((x=>x==="ko"?null:x)(localStorage.getItem("rx_lang")))||')
s = s.replace('<a class="btn bg" href="#practice" data-t="cta_practice"></a></div>', '<a class="btn bg" href="#practice" data-t="cta_practice"></a><a class="btn bg" href="#" data-ins><span data-t="ins_btn"></span> ⤓</a></div>', 1)
s = s.replace('<div><b>17</b>LANG</div><div><b>300+</b>MARKETS</div>', '<div><b>16</b>LANG</div><div><b>370+</b>MARKETS</div>', 1)
s = s.replace('17 languages.', '16 languages.')
# install entry points
s = s.replace('<a class="btn bp" style="margin-top:14px" href="#pricing">', '<a class="btn bg" style="margin-top:14px;margin-inline-end:8px" href="#" data-ins><span data-t="ins_btn"></span> ⤓</a><a class="btn bp" style="margin-top:14px" href="#pricing">', 1)
s = s.replace('<meta name="viewport"', '''<link rel="manifest" href="manifest.webmanifest">
<meta name="theme-color" content="#05070D">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="apple-mobile-web-app-title" content="RisingX">
<link rel="apple-touch-icon" href="icons/apple-touch-icon.png">
<link rel="icon" type="image/png" href="icons/favicon.png">
''' + '<meta name="viewport"', 1)
s = s.replace('<script>\nconst POL=', '''<div class="insbar" id="insbar"><img src="icons/icon-192.png" alt=""><b data-t="ins_bar"></b><button class="btn bp" id="insopen" data-t="ins_btn"></button><button class="ix" id="insx" aria-label="close">×</button></div>
<div class="insm" id="insm" role="dialog" aria-modal="true"><div class="insc"><button class="ix" id="insclose" aria-label="close">×</button>
<img src="icons/icon-192.png" alt="" class="insi"><h3 data-t="ins_t"></h3><p data-t="ins_d"></p>
<div class="insg"><div class="inss" id="ins-and"><b data-t="ins_and"></b><ol><li data-t="ins_a1"></li><li data-t="ins_a2"></li></ol></div>
<div class="inss" id="ins-ios"><b data-t="ins_ios"></b><ol><li data-t="ins_i1"></li><li data-t="ins_i2"></li><li data-t="ins_i3"></li></ol></div></div>
<p class="insok" id="insok" data-t="ins_ok"></p>
<button class="btn bp" style="width:100%;margin-top:14px" id="insgo" data-t="ins_btn"></button></div></div>
''' + '<script>\nconst POL=', 1)

# v16: survey feedback
s = s.replace('<div class="ctas"><a class="btn bp" href="#pricing"><span data-t="start"></span> →</a><a class="btn bg" href="#practice" data-t="cta_practice"></a>',
  '<div class="ctas"><a class="btn bp" href="#practice"><span data-t="cta_try"></span> →</a><a class="btn bg" href="#pricing" data-t="cta_plans"></a>', 1)
s = s.replace('<div class="eyebrow">FREE · 10 SIGNALS</div><h3 data-t="bind_t">', '<div class="eyebrow" data-t="bind_opt"></div><h3 data-t="bind_t">', 1)
s = s.replace('<p class="sub" data-t="hero_sub"></p>', '<p class="sub" data-t="hero_sub"></p>', 1)
s = s.replace('<span data-t="ins_btn"></span> ⤓</a></div>', '<span data-t="ins_btn"></span> ⤓</a></div><p class="ctah" data-t="cta_hint"></p>', 1)
# stop-loss visible on free & starter
s = s.replace('<tr><th data-t="r_stop"></th><td class="n">—</td><td class="n">—</td><td class="hc y">✓</td>', '<tr><th data-t="r_stop"></th><td class="y">✓</td><td class="y">✓</td><td class="hc y">✓</td>', 1)
# free plan button -> practice
s = s.replace('<li data-t="f_free4"></li></ul><a class="btn bg" href="#bind" data-t="choose"></a>', '<li data-t="f_free4"></li></ul><a class="btn bg" href="#practice" data-t="choose_free"></a>', 1)
# full numbers + never-do in proof section
FX = ('<div class="fx rv"><h3 data-t="fx_t"></h3><div class="fxg">'
      '<div><b>+364.2%</b><span data-t="fx_fee"></span></div>'
      '<div><b style="color:var(--dn,#FF5A6E)">−66.1%</b><span data-t="fx_dd"></span></div>'
      '<div><b>65 / 303</b><span data-t="fx_sl"></span></div></div><p data-t="fx_note"></p></div>'
      '<div class="nt rv"><h3 data-t="nt_t"></h3><ul>' + ''.join(f'<li data-t="nt{i}"></li>' for i in range(1,7)) + '</ul></div>')
s = s.replace('<div id="vres"></div></div>\n</div></div></section>', '<div id="vres"></div></div>\n</div>' + FX + '</div></section>', 1)
# bind section: optional tag
s = s.replace('<b data-t="bind_t"', '<b data-t="bind_t"', 1)
s = s.replace('</style>', '.ctah{margin-top:12px;font-size:13px;color:var(--mu)}.fx,.nt{margin-top:18px;padding:20px 22px;border:1px solid rgba(255,255,255,.1);border-radius:16px;background:rgba(255,255,255,.025)}.fx h3,.nt h3{font-size:17px;margin-bottom:12px}.fxg{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px}.fxg div{padding:12px 14px;border-radius:12px;background:rgba(255,255,255,.03)}.fxg b{display:block;font-size:26px;font-family:var(--mono,monospace)}.fxg span{font-size:13px;color:var(--mu)}.fx p{margin-top:12px;font-size:12.5px;color:var(--mu);line-height:1.6}.nt ul{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px 18px;list-style:none;padding:0;margin:0}.nt li{font-size:14px;line-height:1.5;padding-inline-start:22px;position:relative}.nt li:before{content:"✕";position:absolute;inset-inline-start:0;color:var(--dn,#FF5A6E);font-weight:800}@media(max-width:820px){.fxg{grid-template-columns:minmax(0,1fr)}.nt ul{grid-template-columns:minmax(0,1fr)}}</style>', 1)
s = s.replace('<a class="btn bp nav-start" href="#pricing" data-t="start">', '<a class="btn bp nav-start" href="#practice" data-t="start">', 1)

# v17: benefits first, real user shares, fold long sections
s = s.replace('<p class="ctah" data-t="cta_hint"></p>', '<ul class="hb"><li data-t="hb1"></li><li data-t="hb2"></li><li data-t="hb3"></li></ul>', 1)
_REV = ['aixbt1','iotx','towns4','lumia','lsk','towns1','aixbt2','towns2']
REVIEWS = ('<section id="reviews"><div class="wrap">'
  '<div class="eyebrow" data-t="rv_eye"></div><h2 data-t="rv_t"></h2><p class="lead" data-t="rv_d"></p>'
  '<div class="rvq">' + ''.join(f'<blockquote class="rv"><p data-t="rv_q{i}"></p><cite data-t="rv_who"></cite></blockquote>' for i in (1,2,3)) + '</div>'
  '<div class="rvg">' + ''.join(f'<figure class="rv"><img src="img/rev/{n}.jpg" alt="" loading="lazy" width="560"><figcaption data-t="rv_date"></figcaption></figure>' for n in _REV) + '</div>'
  '<p class="rvn" data-t="rv_note"></p></div></section>\n')
s = s.replace('<section id="paths" style="padding:48px 0 40px">', REVIEWS + '<section id="paths" style="padding:48px 0 40px">', 1)
s = s.replace('</style>', '.hb{list-style:none;padding:0;margin:16px 0 0;display:grid;gap:8px}.hb li{position:relative;padding-inline-start:26px;font-size:15px;font-weight:600}.hb li:before{content:"✓";position:absolute;inset-inline-start:0;color:var(--lime);font-weight:800}'
  '.rvq{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;margin:22px 0 16px}.rvq blockquote{margin:0;padding:16px 18px;border-radius:14px;background:rgba(255,255,255,.04);border:1px solid rgba(255,255,255,.08)}.rvq p{font-size:16px;font-weight:700;margin:0 0 8px}.rvq cite{font-style:normal;font-size:12px;color:var(--mu)}'
  '.rvg{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px}.rvg figure{margin:0;border-radius:12px;overflow:hidden;border:1px solid rgba(255,255,255,.08);background:#000}.rvg img{display:block;width:100%;height:150px;object-fit:cover;object-position:left top}.rvg figcaption{font-size:11px;color:var(--mu);padding:6px 10px}.rvn{margin-top:12px;font-size:12.5px;color:var(--mu);line-height:1.6}'
  '@media(max-width:820px){.rvq{grid-template-columns:minmax(0,1fr)}.rvg{grid-template-columns:repeat(2,minmax(0,1fr))}.rvg img{height:110px}}'
  'section.fold .wrap>*:not(.eyebrow):not(h2):not(.lead):not(.fbtn){display:none!important}.fbtn{margin-top:14px}</style>', 1)
FOLD_JS = '<script>(function(){const ids=["engine","trial","invite","earn","partners"];ids.forEach(id=>{const s=document.getElementById(id);if(!s)return;const w=s.querySelector(".wrap");const lead=w.querySelector(".lead")||w.querySelector("h2");const b=document.createElement("button");b.className="btn bg fbtn";b.type="button";const upd=()=>{b.textContent=(s.classList.contains("fold")?T.fold_more+" ↓":T.fold_less+" ↑")};b.onclick=()=>{s.classList.toggle("fold");upd()};lead.after(b);s.classList.add("fold");upd();document.querySelectorAll(\'a[href="#\'+id+\'"]\').forEach(a=>a.addEventListener("click",()=>{s.classList.remove("fold");upd()}));const o=window.setLang;window.setLang=function(l){o(l);upd()}});})();</script>'
s = s.replace('</body>', FOLD_JS + '</body>', 1)

# v18 live share wall
FEED = 'https://script.google.com/macros/s/AKfycbzeDoLbOg87AYNDS7ZXnhybfMsssqT_HKzenUJ3HkneWI3WSeSOZUeWpz2crdPE8KDqaw/exec?feed=rx'
FORM = 'https://docs.google.com/forms/d/e/1FAIpQLSc_ds15LSGCpcyfpFke_Z6g4TeD3teBKsZezssDeMlRPPLpVg/viewform'
LIVE = ('<div class="rvl"><span class="rvdot"></span><span id="rvlt"></span>'
  '</div>'
  '<p class="rvrv" data-t="rv_rev"></p>')
s = s.replace('<p class="lead" data-t="rv_d"></p><div class="rvq">', '<p class="lead" data-t="rv_d"></p>' + LIVE.replace('__FORM__', FORM) + '<div class="rvq">', 1)
s = s.replace('</style>', '.rvl{display:flex;flex-wrap:wrap;align-items:center;gap:10px 14px;margin:16px 0 4px;font-size:14px;font-weight:700}'
  '.rvdot{width:9px;height:9px;border-radius:50%;background:var(--lime);box-shadow:0 0 0 0 rgba(190,255,80,.6);animation:rvp 1.8s infinite}'
  '@keyframes rvp{0%{box-shadow:0 0 0 0 rgba(190,255,80,.55)}70%{box-shadow:0 0 0 9px rgba(190,255,80,0)}100%{box-shadow:0 0 0 0 rgba(190,255,80,0)}}'
  '.rvsb{padding:8px 14px;font-size:13px}.rvrv{font-size:12px;color:var(--mu);margin:4px 0 0}'
  '.rvg figure.live figcaption b{color:var(--tx,#fff);font-weight:700}.rvg figure.live figcaption i{display:block;font-style:normal;margin-top:3px;color:var(--mu)}.rvg figure.live figcaption .rvsig{display:block;margin-top:4px;font-size:11.5px;color:var(--lime);font-weight:600}</style>', 1)
LIVE_JS = ('<script>(function(){const F="%s";let n=0;const L=document.getElementById("rvlt");'
  'const lab=()=>{if(L)L.textContent=n>0?T.rv_live.replace("{n}",n):T.rv_live0};lab();'
  'const o=window.setLang;window.setLang=function(l){o(l);lab()};'
  'fetch(F).then(r=>r.json()).then(j=>{n=j.today||0;lab();const g=document.querySelector("#reviews .rvg");if(!g||!j.items||!j.items.length)return;'
  'j.items.slice(0,8).reverse().forEach(it=>{const f=document.createElement("figure");f.className="live";const im=document.createElement("img");im.src=it.img;im.alt="";im.loading="lazy";im.referrerPolicy="no-referrer";'
  'im.onerror=()=>f.remove();const c=document.createElement("figcaption");const b=document.createElement("b");b.textContent=[it.coin,it.side==="S"?"Short":"Long",it.pct].filter(Boolean).join(" · ");c.append(b," ",it.d||"");'
  'if(it.sig){const s=document.createElement("span");s.className="rvsig";s.textContent="⏱ "+it.sig+" KST"+(it.st?" · "+it.st:"");c.append(s)}'
  'if(it.q){const q=document.createElement("i");q.textContent="“"+it.q+"”";c.append(q)}f.append(im,c);g.prepend(f)});'
  'const all=g.querySelectorAll("figure");for(let k=8;k<all.length;k++)all[k].remove()}).catch(()=>{})})();</script>')
s = s.replace('</body>', LIVE_JS % FEED + '</body>', 1)
open(OUT, 'w', encoding='utf-8').write(s)
print('ok', len(s), 'keys', len(keys))
