# AGENTS.md

- Target AtCoder GNU++23. ACL is allowed; do not depend on unavailable external libraries.
- Put reusable headers under the appropriate `library/` category, normally one library per header. Add a category only when needed.
- Prefer 0-indexing, half-open ranges `[l, r)`, and existing API/naming conventions. Keep implementations simple for contest use.
- Document public APIs with concise Doxygen comments; include preconditions, pitfalls, overflow, and complexity when relevant.
- Write comments and Doxygen documentation in Japanese. Keep code, API names, and identifiers in English.
- Put verification code under the matching `verify/` category with the problem URL when a suitable judge problem exists. Compile/test affected code.
- Do not make unrelated changes or break existing APIs without approval. Do not commit or push unless explicitly requested.

## ライブラリ検索・リファレンス

- ライブラリを追加・変更するときは、公開APIのDoxygen、計算量・制約、コンパイル可能な使用例、verify、検索用の補足情報も整備する。
- `.verify-helper/reference/catalog.txt` に用途と別名を登録し、類似ライブラリ、比較グループ、比較表への影響を確認する。削除・改名・API変更時は古い参照も除く。
- 検索インデックスとHTMLは `python .verify-helper/reference/build.py` で生成する。生成物は直接編集しない。
- 既存の `python -m unittest discover -s .verify-helper/tests -v` と検索の `python .verify-helper/reference/test_reference.py` を実行する。環境と手順はREADMEを参照する。
