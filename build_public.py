"""プロジェクトの地図（座標JSON）から、公開用の地図を作る。
自宅と家の近所（中村南）を外し、基準点を駅などにする。使い方:
  python -I build_public.py <座標.json> <出力名> [基準の名前] [緯度,経度]

- 地図は Google マップ（公開用キー GOOGLE_MAPS_API_KEY_PUBLIC を埋め込む。このキーは
  Maps JavaScript API だけ・https://mrdog1.github.io/travel-maps/* だけで使える）。
  公開用キーが見つからないときは、国土地理院タイル＋Leaflet（キーなし）で作る。
  サイト以外（パソコンで直接開くなど）ではキーがはじかれ、自動で Leaflet に切り替わる。
- 手元用キー（GOOGLE_MAPS_API_KEY）は絶対に入れない。作ったあと check_public.py で確かめる。
- 今ある地図にキーだけ入れ直す：python -I build_public.py --rekey
- 基準の名前が spec の points に無いときは「緯度,経度」を付ける（例：光が丘駅 35.7585,139.62889）
"""
import json, os, subprocess, sys, tempfile
sys.stdout.reconfigure(encoding='utf-8')
SKILL = os.path.expanduser('~/.claude/skills/place-map/place_map.py')
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
from public_key import public_key, private_key
PUB, PRIV = public_key(), private_key()
if PUB and PUB == PRIV:
    sys.exit('公開用キーと手元用キーが同じです。secrets.env を確かめてください')
args = sys.argv[1:]
if args and args[0] == '--rekey':  # 今ある maps/*.html のキー欄だけを公開用キーに入れ直す
    import glob, re
    if not PUB:
        sys.exit('GOOGLE_MAPS_API_KEY_PUBLIC が見つかりません')
    n = 0
    for f in sorted(glob.glob(os.path.join(here, 'maps', '*.html'))):
        s = open(f, encoding='utf-8').read()
        s2, c = re.subn(r', KEY="[^"]*";', ', KEY=' + json.dumps(PUB) + ';', s, count=1)
        if c and s2 != s:
            open(f, 'w', encoding='utf-8', newline='').write(s2)
            n += 1
        print(('入れた ' if c else 'キー欄なし ') + os.path.basename(f))
    print(f'{n} 件を書き換えました')
    sys.exit(0)
src, name = args[0], args[1]
base = args[2] if len(args) > 2 else '鷺ノ宮駅'
spec = json.load(open(src, encoding='utf-8'))
pts = [p for p in spec['points'] if '自宅' not in p['name'] and '中村南' not in p.get('addr', '')]  # 家の近所の店も出さない
if len(args) > 3:
    lat, lon = (float(v) for v in args[3].split(','))
else:
    b = next(p for p in pts if p['name'] == base)
    lat, lon = b['lat'], b['lon']
spec['home'] = {'name': base, 'lat': lat, 'lon': lon}
spec['points'] = [p for p in pts if p['name'] != base]
for p in spec['points']:
    for k in list(p):
        if isinstance(p[k], str):
            p[k] = p[k].replace('自宅まで直線約1km、歩いて帰る', '終点').replace('自宅', '家')
        if k in ('km', 'match', 'addr_hit', 'g_addr'):
            p.pop(k)
try:  # 「Googleマップで開く」を店・施設のページにする（../gmap_links.py。公開リポジトリの外にある）
    sys.path.insert(0, os.path.dirname(here))
    import gmap_links
    rep = gmap_links.enrich(spec['points'])
    print('Googleマップのリンク：', {k: sum(1 for _, r in rep if r['status'] == k) for k in ('ok', 'far', 'none')})
    for n, r in rep:
        if r['status'] == 'far':
            print(f"  座標が {r['m']}m 離れている：{n} → {r['g_name']}")
except ImportError:
    print('gmap_links.py が無いので、リンクは座標のままです')
spec['subtitle'] = spec.get('subtitle', '').split('。', 1)[-1].strip() or spec.get('subtitle', '')
tmp = os.path.join(tempfile.mkdtemp(), name + '.json')
json.dump(spec, open(tmp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
out = os.path.join(here, 'maps')
env = dict(os.environ)
if PUB:
    env['GOOGLE_MAPS_API_KEY'] = PUB  # place_map.py はこの名前で読む。手元用キーは渡さない
subprocess.run([sys.executable, '-I', SKILL, tmp, '--out-dir', out, '--data-dir', out,
                '--name', name, '--engine', 'google' if PUB else 'leaflet'], check=True, env=env)
os.remove(os.path.join(out, name + '_座標.json'))
html = open(os.path.join(out, name + '.html'), encoding='utf-8').read()
if PRIV and PRIV in html:
    os.remove(os.path.join(out, name + '.html'))
    sys.exit('手元用キーが入ってしまったので、HTMLを消しました')
print('地図：' + ('Google マップ（公開用キー）' if PUB else 'Leaflet（キーなし）'))
