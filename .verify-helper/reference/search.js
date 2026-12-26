// 検索語を評価する純粋関数。原文はハイライトのために保持する。
const normalize = s => s.normalize("NFKC").toLowerCase().replace(/\s+/g, " ").trim();
const splitName = s => s.replace(/([a-z0-9])([A-Z])/g, "$1 $2")
    .replace(/([A-Z])([A-Z][a-z])/g, "$1 $2").replace(/[_-]+/g, " ");

function parse(query) {
    const groups = [[]], exclude = [];
    for (const [raw] of query.normalize("NFKC").matchAll(/-?"[^"]*"?|\||[^\s|]+/g)) {
        if (/^(or|\|)$/i.test(raw)) {
            if (groups.at(-1).length) groups.push([]);
            continue;
        }
        if (/^and$/i.test(raw)) continue;
        const negative = raw.startsWith("-") && raw.length > 1;
        const token = negative ? raw.slice(1) : raw;
        const text = normalize(token.replace(/^"|"$/g, ""));
        if (text) (negative ? exclude : groups.at(-1)).push({text, phrase:token.startsWith('"')});
    }
    if (groups.length > 1 && !groups.at(-1).length) groups.pop();
    return {groups, exclude};
}

// 英数字の名前だけ、1文字の置換・転置・挿入・削除を許す。
function near(a, b) {
    if (Math.abs(a.length - b.length) > 1) return false;
    if (a.length > b.length) return near(b, a);
    let i = 0;
    while (i < a.length && a[i] === b[i]) ++i;
    if (a.length !== b.length) return a.slice(i) === b.slice(i+1);
    return a.slice(i+1) === b.slice(i+1) ||
        (a[i] === b[i+1] && a[i+1] === b[i] && a.slice(i+2) === b.slice(i+2));
}

function fields(item, api) {
    const list = [];
    function add(label, weight, values, name = false) {
        for (const raw of values.filter(Boolean)) {
            const text = normalize(raw);
            const parts = name ? normalize(splitName(raw)).split(/[^\p{L}\p{N}]+/u) : [];
            list.push({label, weight, raw, text, parts, name});
        }
    }
    if (api) {
        add("API", 110, [api.name, api.full], true);
        return list;
    }
    add("名前", 110, [item.title, item.id, ...item.names], true);
    add("API", 95, item.api.flatMap(a => [a.name, a.full]), true);
    add("用途", 75, [item.use, ...item.tags, item.mode]);
    add("カテゴリ", 65, [item.category, item.label], true);
    add("パス", 60, [item.path, item.path.split("/").pop()]);
    add("条件", 45, [item.limit]);
    add("宣言", 38, item.api.map(a => a.sig));
    add("説明", 30, [item.doc, item.extra, ...item.api.filter(a=>a.kind==="EXTERNAL").map(a=>a.doc)]);
    add("使用例", 20, item.examples);
    return list;
}

function match(fields, term, mode, fuzzy) {
    const q = term.text;
    let best = null;
    for (const f of fields) {
        if (best && f.weight + 70 <= best.score) continue;
        let bonus = -1, hit = q;
        if (f.text === q) bonus = 70;
        else if (mode !== "exact") {
            if (f.text.startsWith(q)) bonus = 26;
            else if (mode === "partial" && f.text.includes(q)) bonus = 0;
            if (f.name && !term.phrase) {
                if (f.parts.includes(q)) bonus = Math.max(bonus, 20);
                else if (f.parts.some(w => w.startsWith(q))) bonus = Math.max(bonus, 8);
                if (bonus < 0 && mode === "partial" && fuzzy && /^[a-z0-9_]{4,48}$/.test(q)) {
                    const close = [f.text,...f.parts].find(w => near(q, w));
                    if (close) { hit = close; bonus = -62; }
                }
            }
        }
        const score = f.weight + bonus;
        if (bonus !== -1 && (!best || score > best.score))
            best = {score, label:f.label, raw:f.raw, hit, fuzzy:hit !== q};
    }
    return best;
}

function createSearch(data) {
    const library = data.items.map(item => ({item, fields:fields(item)}));
    const byID = new Map(data.items.map(item => [item.id,item]));
    const api = Object.values(data.api).flat().map(([id, i]) => {
        const item = byID.get(id), a = item.api[i];
        return {item, api:a, fields:fields(item, a)};
    });
    return (query, options = {}) => {
        const {groups, exclude} = parse(query);
        const {mode="partial", category, tag, status, ids, fuzzy=true} = options;
        const results = [];
        for (const row of options.api ? api : library) {
            const {item, fields} = row;
            if ((category && category !== item.category) || (tag && !item.tags.includes(tag)) ||
                (ids && !ids.includes(item.id)) || (status && item.status !== status)) continue;
            if (exclude.some(t => match(fields,t,mode,false))) continue;
            let best = null;
            for (const terms of groups) {
                const hits = [];
                for (const t of terms) {
                    const m = match(fields,t,mode,fuzzy);
                    if (!m) break;
                    hits.push(m);
                }
                if (hits.length !== terms.length) continue;
                const together = terms.map(t=>t.text).join("");
                const bonus = terms.length>1 && [item.title,...item.tags].some(t=>normalize(t).includes(together)) ? 65 : 0;
                const score = hits.reduce((s,h) => s+h.score,bonus);
                if (!best || best.score < score) best = {item, api:row.api, hits, score};
            }
            if (best) results.push(best);
        }
        return results.sort((a,b) => b.score-a.score);
    };
}
