"""C++ 宣言・Doxygen・用途別の補足から、通信不要のリファレンスを生成する。"""
import argparse
from collections import defaultdict
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import subprocess

import yaml

from clang.cindex import AccessSpecifier, CursorKind as K, Index, TranslationUnit

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
REPO = "https://github.com/ryo12123434/competitive-programming-library"
CATEGORY = dict(algorithm="アルゴリズム", data_structure="データ構造", graph="グラフ・木",
                string="文字列", math="数学", geometry="計算幾何", debug="デバッグ")


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()


def matches_revision(path, source, revision):
    blob = subprocess.run(["git", "show", f"{revision}:{path.as_posix()}"],
                          cwd=ROOT, capture_output=True, check=False)
    return blob.returncode == 0 and blob.stdout == source.encode("utf8")


def rows(path, columns):
    seen = set()
    for n, line in enumerate(path.read_text(encoding="utf8").splitlines(), 1):
        if not line.strip() or line.startswith("#"):
            continue
        values = [v.strip() for v in line.split("|")]
        if len(values) != columns or not all(values) or values[0] in seen:
            raise ValueError(f"{path}:{n} 項目不足または重複: {line}")
        seen.add(values[0])
        yield values


def catalog(headers, path):
    entries = {}
    for key, title, names, tags, use, limit, mode in rows(path, 7):
        english = key.replace("_", " ").title()
        names = [english if name == "*" else name for name in names.split("/")]
        if not all(names) or mode not in "静的 動的 一括 計算 内部 互換 動的オフライン 静的オフライン".split():
            raise ValueError(f"{key}: 別名または処理方式が不正")
        entries[key] = dict(id=key, title=title, names=names, tags=tags.split(),
                            use=use, limit=limit, mode=mode)
    if headers.keys() != entries.keys():
        raise ValueError(f"未登録 {headers.keys()-entries.keys()} / 削除・改名済み {entries.keys()-headers.keys()}")
    return entries


def groups(entries, path):
    result = []
    tags = {t for item in entries.values() for t in item["tags"]}
    for title, targets, focus in rows(path, 3):
        selected = set(targets.split())
        if selected - tags:
            raise ValueError(f"{title}: 不明なタグ {selected-tags}")
        ids = [k for k, v in entries.items() if selected.intersection(v["tags"])]
        result.append(dict(title=title, ids=ids, focus=focus))
    return result


def clean(comment):
    text = re.sub(r"^\s*(?:/\*\*|///|\*(?!/)) ?", "", comment or "", flags=re.M)
    return text.replace("*/", "").strip()


def without_examples(doc):
    return re.sub(r"@code.*?@endcode", "", doc, flags=re.S).strip()


def documentation(source):
    comments = re.findall(r"/\*\*.*?\*/|(?:^[ \t]*///[^\n]*\n?)+", source, re.M | re.S)
    doc = "\n\n".join(map(clean, comments))
    examples = [ex.strip() for ex in re.findall(r"@code\s*\n(.*?)@endcode", doc, re.S)]
    if not examples or "@brief" not in doc:
        raise ValueError("Doxygen の @brief / @code が必要です")
    return without_examples(doc), examples


def costs(doc):
    # 式の記号や償却・期待値などの限定を含め、元コメントの文を保つ。
    result = []
    for block in doc.split("\n\n"):
        for part in re.split(r"(?=@\w+)", block):
            if part.startswith("@par Complexity") or re.search(r"O\(|保持空間|空間計算量", part):
                line = re.sub(r"^@(par Complexity|brief|note|pre)\s*", "", part).strip()
                if line and line not in result:
                    result.append(line)
    return result


TYPES = {K.CLASS_DECL, K.CLASS_TEMPLATE, K.STRUCT_DECL, K.ENUM_DECL}
CALLS = {K.FUNCTION_DECL, K.FUNCTION_TEMPLATE, K.CXX_METHOD, K.CONSTRUCTOR,
         K.DESTRUCTOR, K.CONVERSION_FUNCTION}
ALIASES = {K.TYPE_ALIAS_DECL, K.TYPE_ALIAS_TEMPLATE_DECL, K.TYPEDEF_DECL}
DATA = {K.FIELD_DECL, K.VAR_DECL, K.ENUM_CONSTANT_DECL, K.CONCEPT_DECL}


def declarations(headers, entries):
    # 単一の翻訳単位で宣言を解決。関数本体を読み飛ばし、局所変数は収録しない。
    paths = {p.resolve(): k for k, p in headers.items()}
    src = "".join(f'#include "{p.as_posix()}"\n' for p in headers.values())
    builtin = subprocess.check_output(["g++", "-print-file-name=include"], text=True).strip()
    tu = Index.create().parse("reference.cpp", unsaved_files=[("reference.cpp", src)],
                              args=["-std=gnu++23", "-DLOCAL", "-I.", "-idirafter", builtin],
                              options=TranslationUnit.PARSE_SKIP_FUNCTION_BODIES |
                                      TranslationUnit.PARSE_DETAILED_PROCESSING_RECORD)
    errors = [str(d) for d in tu.diagnostics if d.severity >= d.Error]
    if errors:
        raise ValueError("\n".join(errors))

    def visit(node, key, scope="", friend=False):
        kind = node.kind
        name = node.spelling
        if kind == K.FRIEND_DECL:
            for child in node.get_children():
                visit(child, key, scope, True)
            return
        if kind == K.NAMESPACE:
            if name and not name.endswith("detail"):
                for child in node.get_children():
                    visit(child, key, scope + name + "::")
            return
        if node.access_specifier in (AccessSpecifier.PRIVATE, AccessSpecifier.PROTECTED):
            return
        if not name or kind not in TYPES | CALLS | ALIASES | DATA | {K.MACRO_DEFINITION}:
            return
        if kind == K.MACRO_DEFINITION and "_DETAIL_" in name:
            return
        item = entries[key]
        children = list(node.get_children())
        end = next((c.extent.start.offset for c in children if c.kind == K.COMPOUND_STMT),
                   node.extent.end.offset)
        raw = item["source"].encode()[node.extent.start.offset:end].decode()
        if re.search(r"=\s*delete\s*$", raw):
            return
        signature = " ".join(raw.split())
        if kind in TYPES:
            signature = signature.split("{")[0].strip()
        if kind == K.MACRO_DEFINITION:
            signature = re.match(r"\w+(?:\([^)]*\))?", signature)[0]
        if kind in DATA:
            signature = node.type.spelling + " " + name
        if kind in (K.CONSTRUCTOR, K.DESTRUCTOR):
            name = name.split("<")[0]
        doc = without_examples(clean(node.raw_comment))
        if friend:
            # 隠れ friend はメンバではなく ADL で見つかる自由関数。
            scope = scope.rstrip(":").rpartition("::")[0]
            scope = scope + "::" if scope else ""
        api = dict(name=name, full=scope+name, sig=signature, line=node.location.line,
                   kind=kind.name, doc=doc, result=node.result_type.spelling if kind in CALLS - {K.CONSTRUCTOR, K.DESTRUCTOR} else "",
                   args=[c.displayname or c.type.spelling for c in children if c.kind == K.PARM_DECL])
        item["api"].append(api)
        if kind in TYPES:
            for child in node.get_children():
                visit(child, key, scope + name + "::")

    local = {}
    for node in tu.cursor.get_children():
        file = node.location.file
        if not file:
            continue
        if file.name not in local:
            local[file.name] = paths.get(Path(file.name).resolve())
        key = local[file.name]
        if key and node.kind != K.MACRO_INSTANTIATION:
            visit(node, key)


def dependencies(file, paths, seen=None):
    if seen is None:
        seen = set()
    if file.resolve() in seen:
        return []
    seen.add(file.resolve())
    result = []
    for delimiter, name in re.findall(r'^\s*#\s*include\s*([<"])([^">]+)[">]', file.read_text(encoding="utf8"), re.M):
        if delimiter == "<" and not name.startswith("library/"):
            if name.startswith("atcoder/"):
                result.append(name)
            continue
        dep = next((paths[p.resolve()] for p in (file.parent/name, ROOT/name) if p.resolve() in paths), None)
        if not dep:
            fixture = (file.parent/name).resolve()
            if fixture.is_relative_to(ROOT/".verify-helper"/"tests") and fixture.is_file():
                result.extend(dependencies(fixture, paths, seen))
                continue
            raise ValueError(f"{file}: 未解決のinclude {name}")
        result.append(dep)
    return list(dict.fromkeys(result))


def extensions(entries):
    # 型別名が提供する外部APIだけを補足し、例で利用可能性も確認する。
    for spec in json.loads((HERE/"aliases.json").read_text()):
        item = entries[spec["id"]]
        alias = spec["alias"]
        declaration = next(a for a in item["api"] if a["name"] == alias and "ALIAS" in a["kind"])
        sample = item["include"] + "\n#include <cassert>\nint main(){ " + spec["example"] + " }"
        if spec["name"] + "(" not in sample or spec["name"] + "(" not in spec["sig"]:
            raise ValueError(f"外部APIの使用例不一致: {spec}")
        subprocess.run(["g++", "-std=gnu++23", "-I.", "-x", "c++", "-", "-fsyntax-only"],
                       text=True, input=sample, check=True)
        item["examples"].append(sample)
        item["api"].append(dict(name=spec["name"], full=alias+"::"+spec["name"], sig=spec["sig"],
                                kind="EXTERNAL", line=declaration["line"], args=spec["args"], result=spec["result"],
                                doc=spec["doc"]))


def verification(item, markdown):
    if markdown:
        path = markdown/(item["path"] + ".md")
        data = yaml.safe_load(path.read_text(encoding="utf8").split("---\n", 2)[1])["data"]
        if data["path"] != item["path"] or data["code"].strip() != item["source"].strip():
            raise ValueError(f"古い verify-helper 出力: {path}")
        verified = [v["path"] for v in data["_extendedVerifiedWith"]]
        for test in verified:
            if not test.startswith("verify/") or not Path(test).is_file():
                raise ValueError(f"不明なverifyリンク: {test}")
        item["tests"] = sorted(set(item["tests"]).union(verified))
        status = data["verificationStatus"]
        if status in {"LIBRARY_ALL_WA", "LIBRARY_SOME_WA"}:
            return "未通過"
        if status == "LIBRARY_ALL_AC":
            return "成功"
        if status == "LIBRARY_PARTIAL_AC":
            return "未確認あり"
    return "登録あり" if item["tests"] else "未登録"


def comparison(entries, path):
    for key, *fields in rows(path, 5):
        if key not in entries:
            raise ValueError(f"{key}: 比較対象なし")
        names = {a["name"] for a in entries[key]["api"]}
        used = set(re.findall(r"(?<![a-zA-Z])[a-z][a-z_0-9]+", " ".join(fields)))
        unknown = used - names - {"log"}
        if unknown:
            raise ValueError(f"{key}: 比較表に不明なAPI {unknown}")
        entries[key]["comparison"] = fields


def discover(root):
    headers = {}
    for p in sorted(root.rglob("*.hpp")):
        if p.stem in headers:
            raise ValueError(f"ヘッダID重複: {p}")
        headers[p.stem] = p
    return headers


def assemble(markdown=None):
    headers = discover(Path("library"))
    entries = catalog(headers, HERE/"catalog.txt")
    paths = {p.resolve(): k for k, p in headers.items()}
    revision = git("rev-parse", "HEAD")
    for key, p in headers.items():
        item = entries[key]
        source = p.read_bytes().decode("utf8")
        doc, examples = documentation(source)
        category = p.parts[1]
        updated = git("log", "-1", "--format=%cI", revision, "--", str(p))
        changed = not matches_revision(p, source, revision)
        md = p.with_suffix(".md")
        item.update(path=str(p), category=category, label=CATEGORY.get(category, category),
                    updated="ローカル変更" if changed else updated, source=source, doc=doc, examples=examples,
                    extra=md.read_text(encoding="utf8") if md.is_file() else "", costs=costs(doc), api=[], tests=[],
                    include=f'#include "{p}"', deps=dependencies(p, paths))
    declarations(headers, entries)
    extensions(entries)
    comparison(entries, HERE/"comparison.txt")
    for test in sorted(Path("verify").rglob("*.test.cpp")):
        for key in dependencies(test, paths):
            if key in entries:
                entries[key]["tests"].append(str(test))
    index = defaultdict(list)
    for key, item in entries.items():
        item["status"] = verification(item, markdown)
        if not item["api"] and item["mode"] not in ("互換", "内部"):
            raise ValueError(f"{key}: 公開宣言なし")
        if not item["costs"] and item["mode"] != "互換":
            raise ValueError(f"{key}: 計算量なし")
        for i, a in enumerate(item["api"]):
            index[a["name"]].append([key, i])

        def similarity(other):
            match = len(set(item["tags"]).intersection(other["tags"]))
            return match + 2 * (other["id"] in item["deps"] or key in other["deps"])
        item["related"] = sorted((k for k in entries if k != key and similarity(entries[k])),
                                 key=lambda k: -similarity(entries[k]))[:6]
    site = yaml.safe_load((ROOT/".verify-helper/docs/_config.yml").read_text())
    reference = site["url"].rstrip("/") + "/" + site["baseurl"].strip("/") + "/reference/"
    return dict(reference=reference, revision=revision, branch=git("branch", "--show-current") or revision, date=git("log", "-1", "--format=%cI", revision),
                built=datetime.now(timezone.utc).isoformat(timespec="seconds"),
                repo=REPO, items=list(entries.values()), api=index, groups=groups(entries, HERE/"groups.txt"))


def render(data, offline):
    def read(name):
        return (HERE/name).read_text(encoding="utf8")
    embedded = json.dumps(dict(data, offline=offline), ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c")
    return (read("index.html").replace("/*CSS*/", read("style.css"))
            .replace("/*JS*/", read("search.js")+"\n"+read("app.js")).replace("/*DATA*/", embedded))


if __name__ == "__main__":
    os.chdir(ROOT)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("build/reference"))
    parser.add_argument("--markdown", type=Path, help="同じ版で oj-verify docs を実行して生成した出力")
    parser.add_argument("--published-at", type=datetime.fromisoformat, help="確認済みソース公開日時（タイムゾーン付き）")
    args = parser.parse_args()
    if args.published_at and not args.published_at.tzinfo:
        parser.error("--published-at にはタイムゾーンが必要です")
    out = args.output
    data = assemble(args.markdown)
    if args.published_at and any(x["updated"] == "ローカル変更" for x in data["items"]):
        parser.error("未コミットのヘッダがあるため、ソース公開日時を設定できません")
    data["published"] = args.published_at.isoformat() if args.published_at else None
    out.mkdir(exist_ok=True, parents=True)
    for name, offline in [("index.html", False), ("cpl-offline.html", True)]:
        (out/name).write_text(render(data, offline), encoding="utf8")
    print(f"{len(data['items'])} headers, {sum(map(len,data['api'].values()))} declarations → {out}")
