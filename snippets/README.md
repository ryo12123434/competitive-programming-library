# VSCode スニペット・早見表

C++ ファイルで prefix を入力し、補完候補を選んで展開します。候補が出ない場合は `Ctrl+Space`、
またはコマンドパレットの「Snippets: Insert Snippet」を使います。`Tab` で編集項目を順に移動し、
最後に `$0` の位置へ移ります。すべて `scope: "cpp"`、GNU++23 用です。

## 導入

`snippets/` に置くだけでは VSCode は自動で読み込みません。次のどちらかに
必要な `.code-snippets` ファイルをコピーしてください。Markdown ファイルはコピー不要です。

- **すべての作業フォルダで使う**：ユーザースニペットのフォルダへコピーする。
  Windows は `%APPDATA%\Code\User\snippets`、Linux は `~/.config/Code/User/snippets`、
  macOS は `~/Library/Application Support/Code/User/snippets`。
- **特定のワークスペースだけで使う**：そのフォルダの `.vscode/` にコピーする。

Windows の PowerShell で、このリポジトリのルートからスニペットを導入する例です。

```powershell
$snippetDir = Join-Path $env:APPDATA 'Code\User\snippets'
New-Item -ItemType Directory -Force $snippetDir | Out-Null
Copy-Item .\snippets\*.code-snippets $snippetDir
```

別の VSCode プロファイル、Insiders、リモート環境では保存先が異なる場合があります。
「Snippets: Configure Snippets」から利用中の環境の保存先を開いてください。
同じスニペットをユーザー領域と `.vscode/` の両方に置くと補完が重複します。

更新時はコピー先も上書きします。以前の `competitive-programming.code-snippets` と
`competitive-programming-lazy.code-snippets` はコピー先から削除してください。
別途 `cpp.json` などに登録していた `atcmain` も、本ファイル群と併用するなら重複登録を解除します。

スニペットは include パスや ACL をインストールしません。リポジトリ外から自作ヘッダを使う場合は、
コンパイラに `-I <このリポジトリのルート>`、IntelliSense の includePath に同じルートを設定します。
ACL のヘッダもコンパイラから見える状態にします。`main` のデバッグ用 include は `-DLOCAL` 時に有効です。

## 一覧

| ファイル | prefix | 挿入場所・用途 |
| --- | --- | --- |
| `template.code-snippets` | `main` / `atcmain` | 空のファイルにメインテンプレート全体 |
| 同上 | `lambda` | 関数内：通常のラムダ式 |
| 同上 | `lambda-rec` | 関数内：`auto&& self` を使う再帰ラムダ式 |
| 同上 | `grid-check` | ループ内：グリッドの範囲外なら `continue` |
| `integer.code-snippets` | `int128-io` / `uint128-io` | 関数内：128bitの10進入出力 |
| 同上 | `bigint` | グローバル：Boost `cpp_int` の include と型エイリアス |
| 同上 | `bigint-convert` | 関数内：128bitと `cpp_int` の範囲検査付き変換 |
| 同上 | `integer-div` / `isqrt` | 関数内：床・天井除算／非負整数の平方根の床 |
| 同上 | `wide-mul` / `checked-int` | 関数内：64bitの積を128bitへ拡張／範囲検査付き加算・乗算 |
| `lazy-segtree.code-snippets` | `lazy-assign-min` / `lazy-assign-max` / `lazy-assign-sum` | グローバル：ACL の区間代入設定 |
| 同上 | `lazy-add-min` / `lazy-add-max` / `lazy-add-sum` | グローバル：ACL の区間加算設定 |
| 同上 | `lazy-init` | 関数内：葉の長さを 1 として初期化 |
| 同上 | `lazy-help` | コメント：更新・取得・型・計算量 |
| `implicit-treap.code-snippets` | `treap-add` / `treap-affine` | グローバル：区間加算／アフィン変換・区間和 |
| 同上 | `treap-init` | 関数内：初期列から構築 |
| 同上 | `treap-help` | コメント：挿入・削除・反転・rotate・作用の条件 |
| `mo.code-snippets` | `mo-sum` / `mo-directional` | 関数内：区間和／左右別コールバックの枠 |
| 同上 | `mo-help` | コメント：登録・実行・状態の初期化・計算量 |
| `sparse-table.code-snippets` | `sparse-min` | グローバル：最小値用の演算・型 |
| 同上 | `sparse-init` | 関数内：初期配列から構築・非空区間の取得 |
| 同上 | `sparse-help` | コメント：演算の条件・区間規約・計算量 |
| `geometry.code-snippets` | `geometry` | グローバル：必要なヘッダと `Point` の型を定義 |
| 同上 | `polar-sort` / `hull` | 関数内：偏角ソート／凸包 |
| 同上 | `segment-cross` / `ccw` / `polygon-area` | 関数内：閉線分交差／3点の向き／符号付き面積の2倍 |
| `advanced.code-snippets` | `beats` / `persistent-seg` | 関数内：Beats／経路コピー型の永続セグ木 |
| 同上 | `kmp` / `aho` / `sam` / `booth` | 関数内：文字列検索／最小巡回表現 |
| 同上 | `dynamic-connect` / `virtual-tree` | 関数内：辺の追加削除を一括処理／仮想木 |
| 同上 | `dsu-tree` / `two-edge` | 関数内：部分木の異なる色数／2辺連結成分 |
| 同上 | `swag` / `disjoint-table` | 関数内：順序付き Queue 集約／静的な非冪等区間集約 |
| `gaps.code-snippets` | `mst` / `cycle` / `euler-trail` / `floyd` / `namori` | 関数内：無向辺IDは入力配列の添字。有向・無向を指定 |
| 同上 | `cartesian` / `slide-min` | 関数内：Min Cartesian Tree／固定窓最小値。最大値版もヘッダに用意 |
| 同上 | `slope` / `monotone-min` / `dc-dp` | 関数内：凸関数／単調な最適位置を持つ行列・DP専用 |
| 同上 | `gf2-solve` / `knapsack` | 関数内：係数1の変数添字から方程式を登録／0/1 Knapsack |
| 同上 | `bit2d` / `range2d` / `range-add-bit` | 関数内：点加算矩形和／静的矩形内点数／区間加算和 |
| 同上 | `parallel-bs` / `mo-updates` | 関数内：更新回数に単調なクエリ／点更新付きオフライン区間和 |

`gaps` も先頭コメントのヘッダをグローバルで include します。`mo-updates` は1更新・1クエリの例なので、
実際の入力では登録処理と回答配列のサイズを変更してください。`dc-dp` の到達不能値は `std::nullopt` です。

`advanced` の各スニペットは先頭コメントのヘッダをグローバルで include します。
`persistent-seg`・`swag` は `S op(S,S)` と単位元 `S e()`、`disjoint-table` は `S op(S,S)` を定義してください。
Beats の和は `__int128_t`、空区間の min/max は `std::optional` です。Disjoint Sparse Table の区間は非空に限ります。

`*-help` は実行処理を追加しないコメントの早見表です。関数内・グローバルのどちらにも挿入できます。
生成される変数名はプレースホルダーで変更できますが、早見表内の `tree` / `seg` などは代表名です。
ホバーによる引数の説明は、ヘッダの Doxygen コメントと C/C++ 拡張の IntelliSense を使います。

## よく使う手順・注意点

整数スニペットの先頭コメントにある include はグローバルへ追加します。
`main` の `i128` / `u128` は型エイリアスで、入出力には `read_int128` / `print_int128` などを使います。
Boost は `bigint` を使う場合だけ必要です。[整数処理の仕様・変換例](../library/math/integer.md)も参照してください。

- **遅延セグ木**：設定をグローバルへ挿入し、関数内で `n` を用意して `lazy-init` を展開します。
  初期化側の名前空間・型名を設定とそろえます。例えば `lazy-add-sum` なら
  `lazy_add_sum` / `LazyAddSum`。葉は `{値, 1}`、取得値は `.mn` / `.mx` / `.sum` です。
  代入の操作なしは `std::nullopt` であり、値 `0` の代入は有効な更新です。
- **Treap**：`treap-add` または `treap-affine` → `treap-init`。
  アフィン変換の場合、初期列の要素型を `treap_affine::S` に変更します。
  写像 `{a, b}` は `x → a*x+b`。`composition(f,g)` は `g` の後に `f` です。
  `tree[p]` は値を返すため、書き換えは `set(p,x)` を使います。
- **Mo**：`library/algorithm/mo.hpp` を include し、配列 `a` と `[l,r)` の `queries` を用意します。
  `mo-directional` のコールバックは用途に合わせて実装します。
  `run` ごとに集計状態を空区間に戻し、答えは登録順の `query_id` へ保存します。
- **Sparse Table**：`sparse-min` → 初期配列 `a` → `sparse-init`。
  空区間の取得は不可。演算は結合的かつ冪等である必要があり、区間和には使えません。

添字は 0-indexed、区間は `[l,r)` です。整数の演算では中間値を含むオーバーフローに注意してください。
同じ設定を複数回挿入する場合は、名前空間と型名を変えて定義の衝突を避けます。

## 整数幾何の逆引き

共通の名前空間は `cpl::geometry`、通常の座標型は `long long` です。
まずグローバルで `geometry` を展開すると、6ヘッダと `using P = cpl::geometry::Point<long long>;` を用意できます。
個別の呼び出しスニペットには、必要な include をコメントで明示しています。
ヘッダを関数内に include せず、グローバル側に用意してください。

| やりたいこと | API | snippet / include |
| --- | --- | --- |
| 点を作る・辞書順比較 | `P p{x,y}`、`p < q` | `geometry` / `point.hpp` |
| 内積・外積・向き | `dot(a,b)`、`cross(a,b)`、`cross(a,b,c)`、`ccw(a,b,c)` | `ccw` / `point.hpp`・`ccw.hpp` |
| 距離の2乗 | `norm2(p)`、`dist2(a,b)` | `point.hpp` |
| 原点からの偏角順 | `polar_angle_sort(points)` | `polar-sort` / `polar_angle_sort.hpp` |
| 閉線分上・閉線分交差 | `on_segment(p,s)`、`segments_intersect(s,t)` | `segment-cross` / `segment.hpp` |
| 凸包 | `convex_hull(points, false)` | `hull` / `convex_hull.hpp` |
| 符号付き面積の2倍・向き | `signed_area2(polygon)`、`polygon_orientation(polygon)` | `polygon-area` / `polygon.hpp` |

関数内で呼ぶ例です。`points` は `std::vector<P>` とします。

```cpp
auto boundary = cpl::geometry::convex_hull(points, true); // 辺上の共線点も残す
cpl::geometry::Wide twice = cpl::geometry::signed_area2(boundary);
```

偏角は正の x 軸から反時計回りで、ゼロが先、同方向は短い順です。
凸包は辞書順最小点から反時計回り、始点の再掲なし。全点共線なら `false` は両端、`true` は辞書順全点です。
線分は端点接触・共線の重なり・長さ0も扱います。面積は境界順の単純多角形を想定し、正なら反時計回りです。

各座標の絶対値 `<= 2^62-1` は点演算・各種判定の十分な保証範囲です。
Point の加減算の結果は座標型に収め、面積は各外積と累積の途中も128bitに収めてください。
`Wide` を `cout` に直接渡せない点にも注意します。[数値保証の詳細](../library/geometry/README.md)を参照してください。

## main のデバッグ設定

`-DLOCAL` を付けると、`debug.hpp`・`timer.hpp`・`random.hpp` を読み込みます。
テーブル表示は `debug.hpp` に統合済みなので、互換用の `table_debug.hpp` は重ねて include しません。
`LOCAL` 未定義時の `debug(...)`・`debug_table(...)`・`CPL_SCOPED_TIMER(...)` は何も実行せず、
引数も評価しません。副作用のある式を渡す場合、提出時にはその副作用も消える点に注意してください。

`cpl::debug::Timer` や `cpl::random::Random` などの**クラスを直接使う宣言・式は自動では消えません**。
このテンプレートは `LOCAL` 未定義時にヘッダ自体を読み込まないため、提出時だけ無効にしたいコードは
次のように `#ifdef LOCAL` で囲みます。乱数生成は、ヘッダを常時 include すれば提出時にも実行されます。
Timer は全翻訳単位で `LOCAL` が未定義なら時計を読まず0を返します。
複数翻訳単位で設定が混在する場合、`LOCAL` を定義した翻訳単位の登録後に構築・resetしたTimerは計測します。
グローバルなTimerは、静的初期化順の影響を避けるため `main` 内でresetしてください。
`CPL_SCOPED_TIMER` の無効化は、呼び出し元の `LOCAL` に従います。

関数内に書く例です。

```cpp
CPL_SCOPED_TIMER("solve"); // LOCAL 時にスコープ終了までの時間を表示
#ifdef LOCAL
cpl::debug::Timer timer;
cpl::random::Random rng(42);
debug(rng.integer(-10, 10), timer.elapsed_ms());
#endif
```

`bundle.py` は `#ifdef LOCAL` 内の include と条件分岐をそのまま残します。
展開後の提出コードは `LOCAL` 未定義ならデバッグ用ヘッダがなくてもコンパイルできます。
展開後も `-DLOCAL` で動かす場合は、従来どおりリポジトリの include パスが必要です。
通常の自作ライブラリは従来どおり展開します。

## 検証

```sh
python -m unittest discover -s .verify-helper/tests -p test_snippets.py -v
```

全ファイルの JSON、重複キー・prefix、別名、説明・scope、プレースホルダーの展開を検査します。
展開結果を GNU++23 でコンパイル・実行し、全6種類の遅延セグ木を愚直配列と比較します。
通常ラムダとグリッドは既定値・型や引数の変更・空や境界のケースを検証します。
再帰ラムダは現在の入力用の枠に引数・本体を補い、引数なし・再帰呼び出しも検証します。
メインテンプレートは bundle 前後とも `LOCAL` 有効・無効を検証し、提出版はリポジトリの include パスなしでもコンパイルします。
実行には `g++` と ACL が必要です。

## 第4弾

`round4.code-snippets` の `prime64`・`factor64`・`phi-mu`・`set-transform`・`xor-conv`・`mod-sqrt` は関数内用です。
先頭コメントにあるincludeをグローバルに追加します。型・前提条件は[拡張記録](../docs/extension-round4.md)と各ヘッダを参照してください。

追加分は `bipartite`・`matching`・`centroid`・`biconnected`・`block-cut`・`tree-iso`、
`recurrence`・`berlekamp`・`bostan-mori`・`knuth`・`smawk`・`monotone-cht`・`subset-conv`、
`fast-set`・`dynamic-seg`・`uf-monoid`・`eertree`・`enclosing-circle`・`minkowski` です。
`dynamic-seg` と `uf-monoid` の `op` / `e` はグローバルに定義します。
Bostan–Moriで既存FPSを使う場合は `formal_power_series.hpp` もincludeしてください。

## 第5弾

`round5.code-snippets`も関数内で展開します。先頭コメントのincludeはグローバルに追加してください。

- グラフ：`directed-mst` / `steiner` / `complement` / `range-graph`
- データ構造：`partial-uf` / `sparse-bit2d` / `dynamic-bits` / `dual-seg` / `segment-li`
- 文字列：`suffix-query` / `dynamic-hash` / `runs`
- 数学：`discrete-log` / `segmented-sieve` / `fps-sqrt` / `multipoint` / `interpolate` / `gauss-mod`

`dual-seg`の作用関数・型はグローバルで用意します。`FPS`は`FormalPowerSeries<Mint>`、
`Mint`は対応する素数法modintなどへ変更します。`suffix-query`は全バイト対応のencodeと空文字列処理を含みます。
`runs`には元文字列と逆順文字列のSuffixArrayQueryを渡します。
数値制約・optionalの意味・検証記録は[第5弾の記録](../docs/extension-round5.md)と各ヘッダを参照してください。
