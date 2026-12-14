"""K-water 댐 물 사정 판 — MyWater(K-water 공식 MCP 서버, 키 없음)에서 자료를 받아 dam/data.json 으로 남긴다.

GitHub Actions(.github/workflows/dam-data.yml)가 하루 몇 번 돌린다. 페이지(dam/index.html)는 이 파일만 읽는다 — 방문객마다 MyWater 를 부르지 않는다.
톡톡 방울이 키오스크(dam.py · drymw.py · drought.py)에서 떼어 온 것이다. 표준 라이브러리만 쓴다.

  live    댐 38곳 지금 저수율 · 수위 · 저수량 — list_dam_storage 1회(서버 지침: 여러 댐은 이 도구로 한 번에). 돌 때마다
  normal  예년 대비 저수량 — get_kdm_data(include=drought) 댐마다. 일자료라 하루 한 번
  drought 가뭄단계 — 2025 댐용수공급조정기준(9차) 곡선(dam/curves) + MyWater 일별 저수량 545일. 하루 한 번

    python dam/fetch.py            # 하루 한 번 것은 오늘 받았으면 건너뜀
    python dam/fetch.py --all      # 다 새로
"""
import concurrent.futures
import csv
import datetime
import itertools
import json
import pathlib
import sys
import urllib.error
import urllib.request

HERE = pathlib.Path(__file__).parent
OUT = HERE / 'data.json'
URL = 'https://mcp.naru.build/mcp'
SERVICE = 'eum-jium-dam-board'
HOME = {'name': '한국수자원공사 물정보포털(MyWater™)', 'url': 'https://www.water.or.kr', 'brand': 'MyWater는 K-water의 고유 브랜드입니다.'}
KST = datetime.timezone(datetime.timedelta(hours=9))
META = json.loads((HERE / 'dams.json').read_text(encoding='utf-8'))['dams']

_ids = itertools.count(1)
_sid = None


# ---------- MyWater (MCP, streamable HTTP) ----------
def _post(body, timeout=60):
    h = {'Content-Type': 'application/json', 'Accept': 'application/json, text/event-stream', 'User-Agent': f'{SERVICE}/1.0'}
    if _sid:
        h['Mcp-Session-Id'] = _sid
    req = urllib.request.Request(URL, json.dumps(body, ensure_ascii=False).encode('utf-8'), h, method='POST')
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.headers.get('Mcp-Session-Id'), r.headers.get('Content-Type', ''), r.read().decode('utf-8')


def _answer(kind, raw, rid):
    if 'event-stream' not in kind:
        return json.loads(raw)
    for line in raw.splitlines():
        if line.startswith('data:') and line[5:].strip():
            o = json.loads(line[5:])
            if o.get('id') == rid:
                return o
    raise ValueError('MyWater 응답에 답이 없음')


def _rpc(method, params, timeout=60):
    rid = next(_ids)
    _, kind, raw = _post({'jsonrpc': '2.0', 'id': rid, 'method': method, 'params': params}, timeout)
    o = _answer(kind, raw, rid)
    if 'error' in o:
        raise RuntimeError(f"MyWater {method}: {o['error'].get('message')}")
    return o['result']


def connect():
    global _sid
    _sid = None
    rid = next(_ids)
    sid, kind, raw = _post({'jsonrpc': '2.0', 'id': rid, 'method': 'initialize',
                            'params': {'protocolVersion': '2025-03-26', 'capabilities': {}, 'clientInfo': {'name': SERVICE, 'version': '1.0'}}})
    _answer(kind, raw, rid)
    _sid = sid
    _post({'jsonrpc': '2.0', 'method': 'notifications/initialized'})


def call(tool, args, timeout=90):
    try:
        r = _rpc('tools/call', {'name': tool, 'arguments': args}, timeout)
    except urllib.error.HTTPError as e:
        if e.code not in (400, 404):
            raise
        connect()
        r = _rpc('tools/call', {'name': tool, 'arguments': args}, timeout)
    data = r.get('structuredContent') or {}
    text = '\n'.join(c.get('text', '') for c in r.get('content', []) if c.get('type') == 'text')
    return {'text': text, 'data': data, 'error': bool(r.get('isError'))}


def source(data, fallback=None):
    data = data or {}
    f = fallback or HOME
    return {'name': data.get('source_name') or f['name'], 'url': data.get('source_url') or f['url'], 'brand': data.get('brand_notice') or f['brand']}


def now_kst():
    return datetime.datetime.now(KST)


def stamp(t):
    return f'{t.month}월 {t.day}일 {t.hour:02d}:{t.minute:02d}'


def plain(s):
    return str(s or '').replace(' ', '').replace('다목적댐', '').replace('(본)', '').replace('(3단계)', '').removesuffix('댐')


# ---------- live: 지금 값 ----------
def _rows(data):
    """구조화 응답에서 댐 줄 목록을 찾는다 — 이름이 든 dict 목록 가운데 가장 긴 것"""
    best = []

    def walk(o):
        nonlocal best
        if isinstance(o, list) and o and all(isinstance(x, dict) for x in o):
            if any(any(k in x for k in ('name', 'dam', 'dam_name', 'site_name', '댐', '댐명')) for x in o) and len(o) > len(best):
                best = o
        if isinstance(o, dict):
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    walk(data)
    return best


def _pick(row, *keys):
    for k in keys:
        if row.get(k) is not None:
            return row[k]
    return None


def live_bulk():
    names = [d['mw'] for d in META]
    r = call('list_dam_storage', {'names': names, 'limit': 60})
    if r['error']:
        raise RuntimeError('list_dam_storage 오류: ' + r['text'][:200])
    rows = _rows(r['data'])
    if rows:
        print('[지금 값] 일괄 응답 줄 예:', json.dumps(rows[0], ensure_ascii=False)[:600], flush=True)
        print('[지금 값] 응답 맨 위 열쇠:', list(r['data'].keys())[:20], '·', len(rows), '줄', flush=True)
    out = {}
    for row in rows:
        nm = plain(_pick(row, 'name', 'dam', 'dam_name', 'site_name', '댐', '댐명'))
        d = next((m for m in META if plain(m['mw']) == nm or m['key'] == nm), None)
        if not d:
            continue
        out[d['key']] = {
            'rate': _pick(row, 'storage_rate', 'rate', '저수율', 'storage_rate_pct'),
            'level': _pick(row, 'water_level', 'level', '저수위', 'level_el_m'),
            'vol': _pick(row, 'storage_volume', 'storage', '저수량', 'volume_mcm', 'storage_mcm'),
            'time': _pick(row, 'as_of', 'time', 't', 'observed_at', '시각'),
        }
    return out, source(r['data']), r['data']


def live_one(d):
    r = call('hdaps_get_timeseries', {'name': d['mw'], 'facility_type': 'dam', 'detail': 'latest'})
    rows = r['data'].get('rows') or []
    row = rows[-1] if rows else {}
    if r['error'] or row.get('저수위') is None:
        raise LookupError(d['key'])
    return {'rate': row.get('저수율'), 'level': row.get('저수위'), 'vol': row.get('저수량'),
            'inflow': row.get('유입량'), 'release': row.get('총방류량'), 'time': r['data'].get('as_of') or row.get('t')}, source(r['data'])


def ts_text(t):
    s = ''.join(ch for ch in str(t or '') if ch.isdigit())
    return f'{int(s[4:6])}월 {int(s[6:8])}일 {s[8:10]}:{s[10:12] or "00"}' if len(s) >= 10 else str(t or '')


def live():
    got, src, raw, how = {}, None, None, 'list_dam_storage'
    try:
        got, src, raw = live_bulk()
    except Exception as e:
        print('[지금 값] 일괄 조회 실패 —', type(e).__name__, e, flush=True)
    good = {k: v for k, v in got.items() if v.get('rate') is not None or v.get('level') is not None}
    if len(good) < len(META) // 2:                    # 일괄 응답을 못 읽었으면 댐마다(키오스크 dam.py 와 같은 방식)
        how, good = 'hdaps_get_timeseries', {}
        print(f'[지금 값] 일괄 응답에서 {len(got)}곳만 읽힘 → 댐마다 받기', flush=True)
        if raw is not None:
            (HERE / '_debug_storage.json').write_text(json.dumps(raw, ensure_ascii=False, indent=1)[:200000], encoding='utf-8')
        with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:
            for d, f in [(d, ex.submit(live_one, d)) for d in META]:
                try:
                    good[d['key']], s = f.result(timeout=120)
                    src = src or s
                except Exception as e:
                    print(f'[지금 값] {d["key"]} 못 받음 · {type(e).__name__}', flush=True)
    dams = []
    for d in META:
        v = good.get(d['key'])
        if v:
            dams.append({'key': d['key'], **{k: v.get(k) for k in ('rate', 'level', 'vol', 'inflow', 'release')}, 'time': ts_text(v.get('time'))})
    return {'when': stamp(now_kst()), 'how': how, 'dams': dams, 'miss': [d['key'] for d in META if d['key'] not in good],
            'source': src or HOME}


# ---------- normal: 예년 대비 저수량 (drymw.py) ----------
def normal_one(d):
    site = d['mw']
    r = call('get_kdm_data', {'site_name': site, 'facility_type': 'dam', 'days': 3, 'time_key': 'd_1', 'include': ['drought']})
    x = r['data']
    rows = x.get('rows') or []
    if r['error'] or not rows:
        raise LookupError(d['key'])
    row, cmp, same = rows[-1], x.get('normal_year_comparison') or {}, x.get('same_day_by_year') or {}
    vol, rain = cmp.get('저수량') or {}, cmp.get('누가우량') or {}
    return {'key': d['key'], 'as_of': str(x.get('as_of') or row.get('t') or '')[:8],
            'rate': row.get('저수율'), 'vol': row.get('저수량'), 'vol_normal': vol.get('normal_year'), 'vol_diff': vol.get('difference_percent'),
            'rain': row.get('누가우량'), 'rain_normal': rain.get('normal_year'), 'rain_diff': rain.get('difference_percent'),
            'rate10': (same.get('mean') or {}).get('저수율'), 'rate10_diff': (same.get('diff_from_mean') or {}).get('저수율')}, x


def normal():
    dams, miss, src = [], [], None
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:
        for d, f in [(d, ex.submit(normal_one, d)) for d in META]:
            try:
                x, raw = f.result(timeout=150)
                dams.append(x)
                src = src or source(raw, {'name': 'MyWater™ 댐/보 수문자료', 'url': HOME['url'], 'brand': HOME['brand']})
            except Exception as e:
                miss.append(d['key'])
                print(f'[예년 대비] {d["key"]} 못 받음 · {type(e).__name__} {e}', flush=True)
    if not dams:
        raise LookupError('예년 대비 자료를 한 곳도 못 받음')
    t = now_kst()
    return {'day': f'{t:%Y%m%d}', 'when': stamp(t), 'dams': dams, 'miss': miss, 'source': src or HOME,
            'basis': '예년 = 댐 운영을 시작한 뒤 전 기간의 같은 날 평균(MyWater 원천 「예년저수량」)'}


# ---------- drought: 가뭄단계 (drought.py) ----------
STAGES = [('attention', '관심', 'ATTENTION'), ('caution', '주의', 'CAUTION'), ('alert', '경계', 'ALERT'), ('serious', '심각', 'SERIOUS')]
SEQ = ['NORMAL', 'ATTENTION', 'CAUTION', 'ALERT', 'SERIOUS']
KO = {'NORMAL': '정상', 'ATTENTION': '관심', 'CAUTION': '주의', 'ALERT': '경계', 'SERIOUS': '심각'}
GROUPS = {'소양강': ['충주'], '안동': ['임하']}
LOOKBACK = 545
_CUM = [0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334]


def doy(m, d):
    return _CUM[m - 1] + (28 if m == 2 and d == 29 else d)


class Curve:
    def __init__(self, name):
        self.pts = []
        with open(HERE / 'curves' / f'baseline_{name}_2025.csv', encoding='utf-8-sig') as f:
            for row in csv.DictReader(f):
                m, d = (int(x) for x in row['date_md'].strip().replace('.', '-').replace('/', '-').split('-')[:2])
                self.pts.append((doy(m, d), {k: float(v) for k, v in row.items() if k != 'date_md' and v and v.strip()}))
        self.pts.sort(key=lambda p: p[0])

    def on(self, m, d):
        t, pts = doy(m, d), self.pts
        ds = [p[0] for p in pts]
        if t <= ds[0]:
            (a, lo), (b, hi) = (ds[-1] - 365, pts[-1][1]), (ds[0], pts[0][1])
        elif t >= ds[-1]:
            (a, lo), (b, hi) = (ds[-1], pts[-1][1]), (ds[0] + 365, pts[0][1])
        else:
            i = max(j for j in range(len(ds)) if ds[j] <= t)
            (a, lo), (b, hi) = (ds[i], pts[i][1]), (ds[i + 1], pts[i + 1][1])
        f = (t - a) / (b - a) if b != a else 0.0
        return {k: lo[k] + f * (hi[k] - lo[k]) for k in lo.keys() & hi.keys()}

    def classify(self, v, m, d):
        th = self.on(m, d)
        for key, _, en in reversed(STAGES):
            if key in th and v < th[key]:
                return en, th
        return 'NORMAL', th


def curve_names():
    return sorted(p.name[len('baseline_'):-len('_2025.csv')] for p in (HERE / 'curves').glob('baseline_*_2025.csv'))


def series(name, today):
    start = today - datetime.timedelta(days=LOOKBACK)
    r = call('get_kdm_data', {'site_name': name + '댐', 'facility_type': 'dam', 'measurement_items': ['저수량'], 'time_key': 'd_1',
                              'start_date': f'{start:%Y%m%d}', 'end_date': f'{today:%Y%m%d}'}, timeout=150)
    if r['error']:
        raise LookupError(f'{name}: MyWater 저수량을 못 받음')
    out = {}
    for row in r['data'].get('rows') or []:
        ymd, v = str(row.get('t') or '')[:8], row.get('저수량')
        if len(ymd) == 8 and v is not None:
            out[ymd] = float(v)
    return out


def stage(name, ss):
    curve = Curve(name)
    parts = [name] + GROUPS.get(name, [])
    sers = [ss[n] for n in parts]
    days = sorted(set.intersection(*(set(s) for s in sers))) if all(sers) else []
    if not days:
        raise LookupError(f'{name}: 일별 저수량 없음')
    total = {d: sum(s[d] for s in sers) for d in days}
    state, since = 'NORMAL', None
    for d in days:                                    # 9차 정상회복 규칙: 정상회복선 이상 → 정상, 아니면 격상만
        inst, th = curve.classify(total[d], int(d[4:6]), int(d[6:8]))
        rec = th.get('recovery')
        if rec is not None and total[d] >= rec:
            state, since = 'NORMAL', None
        elif SEQ.index(inst) > SEQ.index(state):
            state, since = inst, since or d
    last = days[-1]
    inst, th = curve.classify(total[last], int(last[4:6]), int(last[6:8]))
    recent = [round(total[d], 1) for d in days[-120:]]
    return {'key': name, 'group': parts if len(parts) > 1 else None, 'stage': state, 'stage_ko': KO[state], 'inst_ko': KO[inst],
            'vol': round(total[last], 1), 'date': f'{int(last[4:6])}월 {int(last[6:8])}일',
            'since': f'{since[:4]}년 {int(since[4:6])}월 {int(since[6:8])}일' if since else None,
            'lines': {KO[en]: round(th[k], 1) for k, _, en in STAGES if k in th},
            'recovery': round(th['recovery'], 1) if 'recovery' in th else None,
            'trend': recent, 'trend_from': days[-len(recent)]}


def drought():
    today = now_kst().date()
    need = sorted({n for c in curve_names() for n in [c] + GROUPS.get(c, [])})
    ss = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:
        for n, f in [(n, ex.submit(series, n, today)) for n in need]:
            try:
                ss[n] = f.result(timeout=200)
            except Exception as e:
                ss[n] = {}
                print(f'[가뭄단계] {n} 저수량 못 받음 · {type(e).__name__} {e}', flush=True)
    out = []
    for n in curve_names():
        try:
            out.append(stage(n, ss))
        except Exception as e:
            print(f'[가뭄단계] {n} 판정 못 함 · {type(e).__name__} {e}', flush=True)
            out.append({'key': n, 'stage': None, 'stage_ko': '자료 없음', 'error': type(e).__name__})
    out.sort(key=lambda r: (-(SEQ.index(r['stage']) if r.get('stage') else -1), r['key']))
    t = now_kst()
    return {'day': f'{t:%Y%m%d}', 'when': stamp(t), 'dams': out,
            'source': {'name': '2025 댐용수공급조정기준(9차) 곡선으로 계산 · 저수량 MyWater™ 일자료', 'url': HOME['url'], 'brand': HOME['brand']}}


def main():
    full = '--all' in sys.argv
    old = json.loads(OUT.read_text(encoding='utf-8')) if OUT.exists() else {}
    today = f'{now_kst():%Y%m%d}'
    connect()
    res = dict(old)
    try:
        res['live'] = live()
    except Exception as e:
        print('[지금 값] 실패', type(e).__name__, e, flush=True)
    for key, fn in (('normal', normal), ('drought', drought)):
        if not full and (old.get(key) or {}).get('day') == today and not (old.get(key) or {}).get('miss'):
            continue
        try:
            res[key] = fn()
        except Exception as e:
            print(f'[{key}] 실패', type(e).__name__, e, flush=True)
    res['updated'] = stamp(now_kst())
    OUT.write_text(json.dumps(res, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    lv = res.get('live') or {}
    print(f"지금 값 {len(lv.get('dams', []))}곳({lv.get('how')}) · 예년 대비 {len((res.get('normal') or {}).get('dams', []))}곳 · 가뭄단계 {len((res.get('drought') or {}).get('dams', []))}곳")
    if not lv.get('dams'):
        sys.exit(1)


if __name__ == '__main__':
    main()
