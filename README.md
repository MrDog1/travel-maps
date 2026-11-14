# travel-maps
旅行・日帰りの候補地マップ（公開用）。GitHub Pages: https://mrdog1.github.io/travel-maps/

- 地図は Google マップ。埋め込むのは**公開用キー**（`GOOGLE_MAPS_API_KEY_PUBLIC`）だけ。このキーは Maps JavaScript API だけ・このサイト（`https://mrdog1.github.io/travel-maps/*`）だけで使える。サイトの外で開くとキーがはじかれ、自動で Leaflet（キーなし）の地図に切り替わる
- 各地点の「Googleマップで開く」は、その店・施設のページに飛ぶ（見つからなかった地点だけ、名前＋座標の検索）
- `build_public.py` でプロジェクトの座標JSONから作る（自宅・家の近所は含めない。基準点は駅など）
- デプロイは GitHub Actions（`.github/workflows/deploy.yml`）。main に push すると Pages に出る

## 地図を足す手順
1. `python -I 公開/build_public.py <座標.json> <英字名> "<基準の駅・門>"` → `公開/maps/` にキーなし・自宅なしの地図ができる
2. `公開/index.html` に1行足す
3. 1つ上のフォルダで `python -I check_public.py` を回す（公開用キー以外のキー・自宅の番地と座標が入っていたら NG）
4. commit・push

## そのほかの道具
- `python -I build_public.py --rekey`：今ある `maps/*.html` に公開用キーを入れ直す（キーを作り直したとき）
- `public_key.py`：公開用キーを読む（環境変数 → `~/.secrets/secrets.env`）。値はどこにも書かない
