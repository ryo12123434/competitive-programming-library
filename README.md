# Competitive Programming Library

AtCoder の GNU++23 環境を想定した、C++ 競技プログラミング用ライブラリです。

## CPL Reference

公開後の [ライブラリ検索・API逆引き・比較](https://ryo12123434.github.io/competitive-programming-library/reference/) から、用途や宣言名でヘッダを探せます。
「オフライン版」で保存した HTML は、検索データ・使用例・ソースを内蔵しています。ファイルをブラウザで開くだけで使えます。

- 「ライブラリ一覧」で `区間 最小値`、`HLD OR LCA`、`"Fenwick Tree" -二次元` のように検索します。空白は AND、`OR` または `|` は選択、先頭の `-` は全候補からの除外、二重引用符はフレーズです。
- 「詳細検索」で完全一致・前方一致・部分一致、カテゴリ、タグ、verify を指定できます。スペル補正は部分一致時の英数字名に限定し、オフにできます。完全一致で空白を含む名前を探す際はフレーズを使います。
- 「API逆引き」で `max_xor` や `FenwickTree::sum` を指定します。型名や名前空間、オーバーロードごとの宣言、引数、戻り値、制約、計算量、使用例を確認できます。個別の例がない場合はヘッダの例を表示します。
- カードの「比較」で選択し、「比較」画面で横に並べます。用途別グループを選ぶと選択が入れ替わります。詳細画面から依存先・関連ライブラリにも移動できます。
- `/` または `Ctrl+K` で検索、`Enter` で履歴保存、`Ctrl+Enter` で先頭を開き、`Esc` で詳細を閉じます。お気に入り、履歴、表示設定、比較対象はブラウザ内に保存します。ローカルファイルではブラウザや保存先によって永続化できない場合があります。
- 共有ボタンは条件を含む Pages URL をコピーします。共有する前に検索語を確認してください。ソースの参照先を固定するには、詳細画面で「固定URL」をコピーします。内蔵ソースの内容が基準コミットと異なるヘッダでは、ソースURLを表示しません。

### コンテストで参照する前に

[AtCoder 公式告知](https://atcoder.jp/home?lang=ja) と参加する大会の「ルール」を確認してください。
実装環境では公式ページへの接続が HTTP 403 で拒否され、最新の規則本文は確認できていません。
生成AIの利用、事前作成コードの公開時期や出典明記、外部ツール・ウェブ参照の可否は、必ず当該大会の規定に従ってください。
AtCoder 運営の個別許可を得ておらず、このツールや収録コードの利用可否は保証しません。

検索は事前に用意した文字列と固定の規則だけで行います。生成AI・外部検索・問題文からの解法推論は使いません。
事前に公開済みの版を確認し、開始前に単一 HTML を保存してください。オフライン版は更新確認や外部通信を行いません。
画面上部の短い SHA を押すと、完全なコミット ID、コミット日時、生成日時、指定されていればソースの公開日時を確認できます。
コミット日時や手元での生成日時だけでは公開を証明できません。公開履歴を別途確認してください。

### 生成・更新

リポジトリ直下で実行します。生成には Git、Python 3.12、GNU++23 の g++ と標準ヘッダ、既存 CI と同じ ACL が必要です。
ACL が標準の探索先にない場合は、その `atcoder/` ディレクトリの親を `CPLUS_INCLUDE_PATH` に設定してください。

```sh
python -m pip install -r .verify-helper/reference/requirements.txt
python .verify-helper/reference/build.py
```

`build/reference/index.html` が Pages 用、`build/reference/cpl-offline.html` が持ち出し用です。
どちらも単独で開けます。生成物は Git 管理外です。ソースの公開時刻に根拠があるときだけ、生成時に
`--published-at` でタイムゾーン付き ISO 8601 日時を指定できます。公開用の生成は変更のないチェックアウトで行います。

- `library/**/*.hpp` の再帰走査が対象の正本です。パス・include・依存、Git の更新日時、Doxygen、同名 Markdown、verify ファイルを収集します。ソースとドキュメントの編集後は毎回再生成します。
- API は libclang で `-std=gnu++23 -DLOCAL` の翻訳単位を解析します。明示的な公開宣言を対象とし、型・別名・公開データ・マクロも数えます。private、protected、削除済み関数、内部の detail 名前空間は除外します。暗黙生成・継承・外部型の全メソッドや別のマクロ構成は網羅しません。
- `.verify-helper/reference/` の `catalog.txt` にヘッダの拡張子を除いた ID、日本語名、英語名・別名、タグ、用途、条件、方式を1行追加します。英語名の `*` はファイル名から補います。ID は全カテゴリで一意にします。改名・削除時は古い行も整理します。
- 類似候補はタグの重なりと依存関係から作ります。`groups.txt` は対象タグと比較の観点、`comparison.txt` は主要操作を並べるための短い補足です。詳細な計算量は Doxygen を参照します。外部型別名の API を補う場合のみ `aliases.json` に使用例を添え、生成時にコンパイルします。
- インデックスは HTML に埋め込みます。検索時は Unicode NFKC と小文字化、識別子の分割を行い、名前・API・用途・本文の一致箇所と一致方法で順位を決めます。英数字名の1文字の挿入・削除・置換・隣接入れ替えも低い優先度で扱います。
- 通常生成で「登録あり」は検証コードが存在することだけを示します。同じソースで `oj-verify docs` を実行し、生成コマンドに `--markdown .verify-helper/markdown` を付けると、verify-helper の記録を反映します。キャッシュを含む記録であり、「未通過」だけで誤答の原因は特定できません。

### 検査と Pages 公開

```sh
python -m pip install playwright==1.51.0
python .verify-helper/reference/test_reference.py --browser chromium
python -m unittest discover -s .verify-helper/tests -v
```

`--browser` にはインストール済みの Chromium 系ブラウザのコマンド名またはパスを指定します。
ローカルファイルを開けない環境では `--memory` で HTML 本文をブラウザに渡せます。この場合、ファイルを直接開く動作は検証対象外です。

`work` への push で `.github/workflows/reference.yml` が両HTMLを生成し、オフライン動作を検査します。
Actions の `cpl-reference` 成果物からも取得できます。
検証の成功後、および `main` への push 時に、`main` の公開ワークフローが既存ドキュメントと最新の `work` の検索ページを同じ成果物にまとめて公開します。
ルートは `main` のドキュメント、`/reference/` は `work` の検索ページです。公開した各版のコミットIDは `/pages-build.json` で確認できます。
Pages へのデプロイは `github-pages` 環境で許可された `main` のワークフローが実行します。

## ディレクトリ構成

```text
library/
  algorithm/
  data_structure/
  graph/
  geometry/
  math/
  string/
verify/
  algorithm/
  data_structure/
  graph/
  geometry/
  math/
  string/
template/
snippets/
```

- `library/`: カテゴリ別のライブラリ本体
- `verify/`: ライブラリに対応する検証コード
- `template/`: AtCoder 提出用テンプレート
- `snippets/`: VSCode の C++ 用スニペット

## VSCode スニペット

`main`（別名 `atcmain`）、遅延セグ木・Treap・Mo・Sparse Table・整数幾何の設定と呼び出し、
`main`（別名 `atcmain`）、遅延セグ木・Treap・Mo・Sparse Table・整数幾何・HLD・Li Chao Treeの設定と呼び出し、
`*-help` のコメント形式の早見表を用意しています。
[一覧・導入方法・使い方](snippets/README.md)を参照してください。
リポジトリ外の作業フォルダでも、VSCode のユーザースニペットへコピーして利用できます。

## 整数幾何

`library/geometry/` に整数の点・向き・偏角ソート・閉線分判定・凸包・多角形の面積を用意しています。
[API・境界ケース・数値保証](library/geometry/README.md)を確認してください。
計算には符号付き128bit整数を使い、座標差は拡張してから求めます。面積の累積には別途上限があります。

## 整数幾何

`library/geometry/` に整数の点・向き・偏角ソート・閉線分判定・凸包・多角形の面積を用意しています。
[API・境界ケース・数値保証](library/geometry/README.md)を確認してください。
計算には符号付き128bit整数を使い、座標差は拡張してから求めます。面積の累積には別途上限があります。

## 木の経路・直線クエリ

- [HLD](library/graph/hld.md)：反復探索による O(N) 構築。頂点・辺の経路と部分木を区間に分解し、ACL Segtree / Lazy Segtree と組み合わせます。非可換演算用に経路順・区間の向きを保持します。
- [Li Chao Tree](library/data_structure/li_chao_tree.md)：クエリ座標を事前指定する座標圧縮方式。直線追加と最小値取得 O(log M)、保持空間 O(M)。評価値は `__int128`、空状態は `std::nullopt` です。


## 全方位DP・整数集合・回文

`rerooting.hpp`、`binary_trie.hpp`、`xor_basis.hpp`、`manacher.hpp` を用意しています。
各ヘッダの Doxygen に API・前提条件・使用例があります。対応するスニペットは `snippets/` にあります。
静的な区間順位には `wavelet_matrix.hpp`、履歴の巻き戻しには `rollback_union_find.hpp` を利用できます。

## 区間・文字列・グラフの拡張

発展的な区間・文字列・木クエリには次のヘッダも利用できます。API・制約・使用例は各ヘッダの Doxygen、
初期化用スニペットは `snippets/advanced.code-snippets` を参照してください。

- 区間：`segment_tree_beats.hpp`、`persistent_segment_tree.hpp`、`swag.hpp`、`disjoint_sparse_table.hpp`
- 文字列：`kmp.hpp`、`aho_corasick.hpp`、`suffix_automaton.hpp`、`booth.hpp`
- グラフ：`offline_dynamic_connectivity.hpp`、`virtual_tree.hpp`、`dsu_on_tree.hpp`、`two_edge_connected_components.hpp`

## ABC・ARC向けの補助アルゴリズム

ABC・ARC向けの追加分は、各ヘッダの Doxygen と `snippets/gaps.code-snippets` から参照できます。

- グラフ：Kruskal、閉路検出、オイラー路、Warshall–Floyd、なもり分解
- 数列・DP：Cartesian Tree、Sliding Window、Slope Trick、Monotone Minima、分割統治DP、Knapsack
- 数学・クエリ：GF(2)連立方程式、2D Fenwick、静的2D Range Tree、並列二分探索、更新付きMo、区間加算Fenwick

## 提出用 bundler

`bundle.py` は `library/` 以下の自作ヘッダを展開し、提出用の 1 ファイルにまとめます。

`#ifdef LOCAL` 内の include は、条件分岐ごとそのまま残します。`LOCAL` 未定義の提出版では
デバッグ用ヘッダが不要です。展開後のコードを `-DLOCAL` で動かす場合は、そのヘッダを参照できる include パスを指定します。
`#ifndef LOCAL` の else 側や `#if defined(LOCAL)` など、LOCAL を直接判定する同等の分岐も扱います。
他の条件式は評価せず、通常の自作ヘッダと `--expand-acl` による ACL の展開は従来どおりです。

通常は bundled ファイルを生成します。

```sh
python bundle.py main.cpp
python bundle.py main.cpp -o submission.cpp
```

標準出力へ直接出すこともできます。

```sh
python bundle.py main.cpp --stdout
python bundle.py main.cpp -o -
```

Windows では次のようにすると、展開した提出コードをそのままクリップボードへコピーできます。

```powershell
python bundle.py main.cpp --stdout | clip
```

ACL も含む提出ファイルを生成する場合は、`--expand-acl` を指定します。

```sh
python bundle.py main.cpp --expand-acl -o submission.cpp
python bundle.py main.cpp --expand-acl --stdout
python bundle.py main.cpp --expand-acl --acl-dir /path/to/ac-library -o submission.cpp
```

通常は `library/` の include だけを展開し、`<atcoder/...>` はそのまま残します。
`--expand-acl` を指定すると、ACL 内部の依存も再帰的に展開して重複を除きます。標準ライブラリの include は残します。
ACL は `CPATH`、`CPLUS_INCLUDE_PATH`、リポジトリ内の `ac-library/` と `atcoder/`、`/usr/local/include`、`/usr/include` の順に探します。
`--acl-dir` では ACL の checkout、include ディレクトリ、または `atcoder/` 自体を指定できます。
展開に必要な ACL ヘッダが見つからない場合はエラーにし、出力ファイルを書き換えません。

