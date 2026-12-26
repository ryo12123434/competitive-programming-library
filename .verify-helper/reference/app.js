"use strict";
const $ = id => document.getElementById(id);
const data = JSON.parse($("catalog").textContent);
const {items, groups, offline, revision, repo} = data;
const localEdits = items.some(x=>x.updated==="ローカル変更");
const byId = new Map(items.map(x => [x.id,x]));
const find = createSearch(data);
const paths = {
    menu:"M3 6h18M3 12h18M3 18h18", close:"m6 6 12 12M6 18 18 6",
    grid:"M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z",
    list:"M3 5h2m4 0h12M3 12h2m4 0h12M3 19h2m4 0h12",
    api:"m7 6-6 6 6 6M17 6l6 6-6 6M14 3l-4 18",
    star:"m12 2 3.1 6.4 7 1-5 5 1 7-6.1-3.3-6.2 3.3 1.1-7-5-5 7-1Z",
    compare:"M9 3V21M15 3v18M6 6H2v12h4M18 6h4v12h-4",
    time:"M3 11a9 9 0 1 1 2 7M3 4v7h6M12 7v5l3 2",
    graph:"M9 5a3 3 0 1 1 6 0 3 3 0 1 1-6 0M2 18a3 3 0 1 1 6 0 3 3 0 1 1-6 0m14 0a3 3 0 1 1 6 0 3 3 0 1 1-6 0M6 15l5-7m2 0 5 7M8 18h8",
    data_structure:"M2 7l10-5 10 5-10 5zM2 12l10 5 10-5M2 17l10 5 10-5",
    algorithm:"M7 3H3v18h4m10 0h4V3h-4M9 8l6 4-6 4",
    math:"M19 4H5l8 8-8 8h14", string:"M4 7V4h16v3M12 4v16m-4 0h8",
    geometry:"M3 20 12 3l9 17H3ZM12 3v17M8 11l13 9",
    debug:"M6 13a6 6 0 0 0 12 0V9H6v4ZM8 9a4 4 0 0 1 8 0M7 2l2 4m8-4-2 4M2 8l4 3m16-3-4 3M2 14h4m12 0h4M3 21l5-4m13 4-5-4M12 13v6",
    moon:"M20 15A9 9 0 0 1 9 3a9 9 0 1 0 11 12Z",
    sun:"M7 12a5 5 0 1 1 10 0 5 5 0 1 1-10 0M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1 1m12 12 1 1M5 19l1-1M18 6l1-1",
    search:"M18 10a8 8 0 1 1-16 0 8 8 0 1 1 16 0Zm-2 6 6 6",
    filter:"M3 7h5m4 0h9M3 17h10m4 0h4M8 5h4v4H8zm5 10h4v4h-4z",
    copy:"M9 8h11v13H9zM15 5V3H4v13h2", arrow:"M4 12h16m-6-6 6 6-6 6",
    back:"M20 12H4m6-6-6 6 6 6", check:"m4 12 5 5L20 6",
    download:"M12 3v12m-5-5 5 5 5-5M4 15v6h16v-6",
    link:"M10 13a5 5 0 0 0 7 0l4-4a5 5 0 0 0-7-7l-2 2M14 11a5 5 0 0 0-7 0l-4 4a5 5 0 0 0 7 7l2-2",
    code:"M7 4a2 2 0 1 0-4 0 2 2 0 1 0 4 0ZM7 20a2 2 0 1 0-4 0 2 2 0 1 0 4 0ZM5 6v12M21 5a2 2 0 1 0-4 0 2 2 0 1 0 4 0ZM19 7c0 9-14 2-14 10"
};
const icon = name => `<svg class="icon" viewBox="0 0 24 24" aria-hidden="true"><path d="${paths[name] || paths.grid}"/></svg>`;
const esc = s => String(s).replaceAll("&","&amp;").replaceAll("<","&lt;").replaceAll(">","&gt;").replaceAll('"',"&quot;");
function button(action, id, symbol, title, label="", cls="") {
    return `<button class="${cls}" data-action="${action}" data-id="${esc(id)}" aria-label="${esc(title)}" title="${esc(title)}">${symbol?icon(symbol):""}${esc(label)}</button>`;
}
function load(key, fallback) {
    try { return JSON.parse(localStorage.getItem("cpl."+key)) ?? fallback; }
    catch { return fallback; }
}
function save(key,value) {
    try { localStorage.setItem("cpl."+key,JSON.stringify(value)); }
    catch { toast("保存できないため、この画面でのみ保持します"); }
}
let toastTimer;
function toast(text) {
    $("toast").textContent = text;
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => $("toast").textContent = "", 2200);
}
const lists = {};
for (const k of ["favorites","recent","compare"]) lists[k] = load(k,[]).filter(id => byId.has(id));
let searches = load("searches",[]);
function remember() {
    const q = $("q").value.trim();
    if (q && searches[0] !== q) {
        searches = [q,...searches.filter(x => x !== q)].slice(0,10);
        save("searches",searches);
    }
}
const navigation = {all:["grid","ライブラリ一覧"], api:["api","API逆引き"], compare:["compare","比較"],
    favorites:["star","お気に入り"], recent:["time","閲覧履歴"]};
const categories = new Map(items.map(x => [x.category,x.label]));
const tags = [...new Set(items.flatMap(x => x.tags))].sort((a,b)=>a.localeCompare(b,"ja"));
const suggestions = [...new Set([...items.flatMap(x=>[x.title,...x.names,x.id]),...tags,...Object.keys(data.api)])];
function options(sel,pairs) {
    $(sel).innerHTML = '<option value="">すべて</option>' + [...pairs].map(([v,s])=>`<option value="${esc(v)}">${esc(s)}</option>`).join("");
}
options("category",categories);
options("tag",tags.map(t=>[t,t]));
options("status",[...new Set(items.map(x=>x.status))].map(t=>[t,t]));
$("lens").innerHTML = icon("search");
$("menu").innerHTML = icon("menu");
$("advanced").innerHTML = icon("filter")+"詳細検索";
$("stats").textContent = `全 ${items.length} ヘッダ　/　${Object.values(data.api).flat().length} API`;
$("version").innerHTML = button("info","","code","バージョン・操作方法",(offline?"固定版 · ":"")+revision.slice(0,7)+(localEdits?"*":""));
function theme(dark) {
    document.documentElement.classList.toggle("dark",dark);
    $("actions").innerHTML = (offline ? "" : `<a download="cpl-${revision.slice(0,7)}.html" href="cpl-offline.html" title="オフライン版を保存">${icon("download")}<span>オフライン版</span></a>`)
        + button("share","","link","Pages の検索URLをコピー") + button("theme","",dark?"sun":"moon","配色を切り替え");
}
theme(load("dark",matchMedia("(prefers-color-scheme: dark)").matches));

let state, page, active, shown, hits, layout=load("layout","grid");
const controls = ["category","mode","tag","status","sort"];
function url(changes, reset=false) {
    const params = new URLSearchParams(reset ? "" : location.hash.slice(1));
    for (const [key, value] of Object.entries(changes)) value ? params.set(key,value) : params.delete(key);
    return "#"+params;
}
function go(changes, reset=false) {
    const next=url(changes,reset);
    if (location.hash===next || (!location.hash&&next==="#")) readState();
    else location.hash=next;
    document.body.classList.remove("open");
}
function readState() {
    state = new URLSearchParams(location.hash.slice(1));
    page = Object.hasOwn(navigation,state.get("page")) ? state.get("page") : "all";
    active = byId.get(state.get("id"));
    if (active) {
        lists.recent = [active.id,...lists.recent.filter(id=>id!==active.id)].slice(0,30);
        save("recent",lists.recent);
    }
    $("q").value = state.get("q") || "";
    $("q").placeholder = page==="api" ? "API名で検索（例：prod、HLD::lca）" : "目的・アルゴリズム・API名で検索…";
    for (const key of controls) {
        $(key).value = state.get(key) || "";
        if ($(key).selectedIndex < 0) $(key).selectedIndex=0;
    }
    $("fuzzy").checked = !state.has("strict");
    if (page==="compare" && state.has("selection")) {
        // 共有URLの閲覧だけで保存済みの比較対象を上書きしない。
        lists.compare=[...new Set(state.get("selection").split(",").filter(id=>byId.has(id)))];
    }
    filters(["tag","mode","status","strict"].some(k=>state.has(k)));
    $("suggestions").hidden=true;
    render();
    window.scrollTo(0,0);
}
function filters(open) {
    $("filters").hidden=!open;
    $("advanced").setAttribute("aria-expanded",String(open));
}
function replaceURL(params) {
    try { history.replaceState(null,"",url(params)); }
    catch { location.replace(url(params)); }
}
function update() {
    const params={q:$("q").value, strict:$("fuzzy").checked?"":"1"};
    for (const k of controls) params[k]=$(k).selectedIndex ? $(k).value : "";
    replaceURL(params);
    render();
}
function sidebar() {
    const nav = (k,id,symbol,label,count,selected) =>
        `<button data-action="${k}" data-id="${esc(id)}" class="${selected?"selected":""}">${icon(symbol)}${esc(label)}<small>${count}</small></button>`;
    $("sidebar").innerHTML = '<h4>メニュー</h4>'+Object.entries(navigation).map(([k,[s,t]])=>
        nav("page",k,s,t,lists[k]?.length ?? "",k===page)).join("")+
        '<hr><h4>カテゴリ</h4>'+nav("category","","list","すべて",items.length,!$("category").value && page!=="compare")+
        [...categories].map(([k,v])=>nav("category",k,k,v,items.filter(i=>i.category===k).length,$("category").value===k)).join("")+
        '<hr><h4>最近の検索</h4>'+(searches.length ? searches.slice(0,5).map(q=>button("search",q,"time",q,q,"history")).join("")+button("clearSearch","","","検索履歴を消去","履歴を消去","muted"):'<small>検索履歴はありません</small>');
}
function mark(text, matches) {
    const terms = [...new Set(matches.map(m=>m.hit))].sort((a,b)=>b.length-a.length);
    if (!terms.length) return esc(text);
    const safe = terms.map(t=>t.replace(/[.*+?^${}()|[\]\\]/g,"\\$&"));
    return escParts(text.normalize("NFKC"), new RegExp(safe.join("|"), "giu"));
}
function escParts(text, pattern) {
    let at=0, html="";
    for (const m of text.matchAll(pattern)) {
        html += esc(text.slice(at,m.index))+"<mark>"+esc(m[0])+"</mark>";
        at=m.index+m[0].length;
    }
    return html+esc(text.slice(at));
}
function evidence(matches) {
    return matches.map(m=>{
        const text=m.raw.replace(/\s+/g," ");
        const at=Math.max(0,normalize(text).indexOf(m.hit)-16);
        return `<div class="evidence">${m.fuzzy?"類似 · ":""}${m.label}　${at?"…":""}${mark(text.slice(at,at+50),[m])}${text.length>at+50?"…":""}</div>`;
    }).join("");
}
function itemLink(x, text=x.names[0], anchor="") {
    return `<a href="${esc(url({id:x.id,api:anchor}))}">${esc(text)}</a>`;
}
function star(x) {
    const on=lists.favorites.includes(x.id);
    return button("favorites",x.id,"star",on?"お気に入りから削除":"お気に入りに追加","","star"+(on?" on":""));
}
function compareBtn(x) {
    const on=lists.compare.includes(x.id);
    return button("compare",x.id,on?"check":"compare",on?"比較から削除":"比較に追加",on?"選択中":"比較","compareBtn"+(on?" on":""));
}
function label(x) {
    return `<span class="category ${esc(x.category)}">${icon(x.category)}${esc(x.label)}</span>`;
}
function card({item:x,hits:m}) {
    return `<article class="card" data-item="${esc(x.id)}">
        <div class="line">${label(x)}<div class="spacer"></div>${star(x)}</div>
        <h2><a href="${esc(url({id:x.id}))}">${mark(x.names[0],m)}</a></h2>
        <div class="jp">${mark(x.title,m)}</div>
        <p>${mark(x.use,m)}</p>${evidence(m)}
        <footer>${button("include",x.id,"copy","include文をコピー","#include")}<div class="spacer"></div>${compareBtn(x)}</footer></article>`;
}

function codeBlock(text, what, sourceId="") {
    return `<div class="code"><div class="line"><span>${esc(what)}</span><div class="spacer"></div>${button(sourceId?"copySource":"copy",sourceId,"copy","コピー","コピー")}</div><pre><code>${esc(text)}</code></pre></div>`;
}
function docText(s) {
    const labels = {brief:"",param:"引数",tparam:"型引数",return:"戻り値",pre:"条件",note:"注意","par Complexity":"計算量"};
    return esc(s).replace(/@(brief|param|tparam|return|pre|note|par Complexity)\s*/g,
        (_,k)=>labels[k]?`<br><b>${labels[k]}</b> `:"").replace(/\n+/g," ");
}
function details(label,body,open=false) {
    return `<details ${open?"open":""}><summary>${esc(label)}</summary>${body}</details>`;
}
function apiRow(x,a,m=[],expanded=false) {
    const anchor=x.api.indexOf(a)+1;
    const title=mark(a.full,m);
    const heading=expanded ? `<div class="line">${label(x)}${itemLink(x,x.names[0],anchor)} ${icon("arrow")}</div>` : "";
    const args=a.args.length ? `引数　${esc(a.args.join(", "))}　` : "";
    let extra="";
    if (expanded) {
        const ex=x.examples.find(e=>e.includes(a.name+"("));
        extra = details("使用条件・計算量・使用例",
            `<p>${esc(x.limit)}</p>${costsHTML(x)}${codeBlock(ex||x.examples[0],ex?"同名APIの使用例":"ライブラリ使用例")}`);
    }
    return `<article class="apiRow" id="api-${esc(x.id)}-${anchor}">${heading}
        <h3>${title} <small>${a.kind==="EXTERNAL"?"外部の型別名":a.kind==="MACRO_DEFINITION"?"マクロ":a.kind==="FIELD_DECL"?"フィールド":""} · L${a.line}</small></h3>
        <code class="signature">${esc(a.sig)}</code>
        <div class="meta">${args}${a.result?"戻り値　"+esc(a.result):""}</div>
        <div class="doc">${docText(a.doc || "所属ライブラリの概要　"+x.use)}</div>${extra}</article>`;
}
function costsHTML(x) {
    return x.costs.length ? `<ul>${x.costs.map(c=>`<li>${esc(c)}</li>`).join("")}</ul>` : "依存先の仕様に従います。";
}
function sourceURL(x, ref=revision) {
    return repo+"/blob/"+ref+"/"+x.path;
}
function links(ids) {
    return `<div class="chips">${ids.map(id=>byId.has(id)?itemLink(byId.get(id)):esc(id)).join("")}</div>`;
}
function detail(x) {
    const target=Number(state.get("api"));
    const source=sourceURL(x);
    const published=!offline && x.updated!=="ローカル変更";
    const info=`<div class="line wrap">${button("back","","back","一覧に戻る",navigation[page][1]+"に戻る")}
        <div class="spacer"></div>${compareBtn(x)}${star(x)}</div>
        <article class="panel">${label(x)}<h1>${esc(x.names[0])}</h1>
        <div class="meta">${[x.title,...x.names.slice(1)].map(esc).join("　/　")}　 ·　${esc(x.mode)}</div>
        <p>${esc(x.use)}</p><p><strong>適用条件　</strong>${esc(x.limit)}</p>
        ${codeBlock(x.include,"インクルード")}
        <div class="line wrap">${published?`<a href="${esc(source)}" target="_blank" rel="noopener">GitHub ↗</a>`:""}
        ${x.updated==="ローカル変更"?"未コミットの変更あり":button("fixed",x.id,"link","コミット固定URLをコピー","固定URL")+button("live",x.id,"copy","ブランチURLをコピー","ソースURL")}
        <small>更新 ${esc(x.updated)}</small></div>
        <h3>関連ライブラリ</h3>${links(x.related)}
        <h3>依存ライブラリ</h3>${x.deps.length?links(x.deps):"自作・ACL への依存なし"}
        <h3>verify　${esc(x.status)}</h3>
        ${x.tests.length?details("関連する検証コード（"+x.tests.length+"）",x.tests.map(t=>`<p>${offline?esc(t):`<a href="${repo}/blob/${revision}/${esc(t)}">${esc(t)}</a>`}</p>`).join("")):"直接対応するテストの登録なし"}
        ${details("計算量とメモリ",costsHTML(x))}
        ${details("使用例（"+x.examples.length+"）",x.examples.map((s,i)=>codeBlock(s,"例 "+(i+1))).join(""),!target)}
        ${details("ソースコード",codeBlock(x.source,x.path,x.id))}
        ${details("ドキュメント全文",`<div class="doc">${docText(x.doc)}</div>${x.extra?"<pre>"+esc(x.extra)+"</pre>":""}`)}
        </article>`;
    $("content").innerHTML = info + `<h2>公開API　${x.api.length}</h2>` +
        (x.api.map(a=>apiRow(x,a)).join("") || "<p>独自の公開宣言はありません。</p>");
    if (target) requestAnimationFrame(()=>$("api-"+x.id+"-"+target)?.scrollIntoView({block:"center"}));
}
function compare() {
    const selected=lists.compare.map(k=>byId.get(k));
    const group=groups.find(g=>g.title===state.get("group") && g.ids.join()===lists.compare.join());
    const title=`<div class="line wrap"><h1>ライブラリ比較</h1><div class="spacer"></div>
        ${button("clearCompare","","close","選択を解除","選択を解除")}</div>`;
    const picker=`<div class="chips">${groups.map(g=>button("group",g.title,"",g.focus,g.title,group===g?"on":"")).join("")}</div>
        <div class="line wrap"><select id="addCompare" aria-label="比較に追加"><option value="">＋ ライブラリを追加</option>${items.filter(x=>!selected.includes(x)).map(x=>`<option value="${esc(x.id)}">${esc(x.names[0])} ・ ${esc(x.title)}</option>`).join("")}</select>
        <small>${selected.length} 件選択中　${esc(group?.focus||"")}</small></div>`;
    const row=(title,fn)=>`<tr><th scope="row">${esc(title)}</th>${selected.map(x=>`<td>${fn(x)}</td>`).join("")}</tr>`;
    const table=`<div class="table"><table><thead><tr><th>比較項目</th>${selected.map(x=>`<th scope="col"><div class="line">${itemLink(x)}${button("compare",x.id,"close","比較から削除")}</div>${esc(x.title)}</th>`).join("")}</tr></thead>
        <tbody>${row("機能・長所",x=>esc(x.use))}${row("方式",x=>esc(x.mode))}
        ${row(group?.focus||"前提・制約",x=>esc(x.limit))}
        ${["構築","更新","クエリ","空間"].map((title,i)=>selected.some(x=>x.comparison) ?
            row(title,x=>x.comparison ? esc(x.comparison[i]) : "下記参照") : "").join("")}
        ${row("計算量詳細",x=>x.comparison ? details("前提と詳細",costsHTML(x)) : costsHTML(x))}
        ${row("API",x=>[...new Set(x.api.map(a=>a.name))].map(esc).join(" · "))}
        ${row("依存先",x=>links(x.deps))}${row("verify",x=>esc(x.status))}</tbody></table></div>`;
    $("content").innerHTML=title+picker+(selected.length?table:'<div class="empty">用途のグループを選ぶか、一覧の「比較」で追加してください。</div>');
}
function render() {
    sidebar();
    $("finder").hidden=Boolean(active)||page==="compare";
    const title=active?.names[0]||navigation[page][1];
    document.title=title+" | CPL Reference";
    if (active) return detail(active);
    if (page==="compare") return compare();
    $("heading").textContent=title;
    const api=page==="api";
    const shortcuts=api ? ["prod","lower_bound","kth","merge","max_xor"] : ["区間 最小値","木 パス","XOR 最大","動的 連結性","BIT"];
    $("quick").innerHTML='<small>検索例</small>'+shortcuts.map(q=>button("search",q,"",q,q)).join("")+
        (page==="recent"?button("clearRecent","","close","履歴を消去","履歴を消去"):"");
    const ids=lists[page];
    hits=find($("q").value,{api,ids,mode:$("mode").value,tag:$("tag").value,
        category:$("category").value,status:$("status").value,fuzzy:$("fuzzy").checked});
    if ($("sort").value==="name") hits.sort((a,b)=>(a.api?.name||a.item.names[0]).localeCompare(b.api?.name||b.item.names[0]));
    else if ($("sort").value==="updated") hits.sort((a,b)=>b.item.updated.localeCompare(a.item.updated));
    else if (page==="recent") hits.sort((a,b)=>ids.indexOf(a.item.id)-ids.indexOf(b.item.id));
    $("count").textContent=hits.length+(api?" 件のAPI":" 件のライブラリ");
    $("view").innerHTML=api?"":button("layout","grid","grid","グリッド表示","",layout==="grid"?"on":"")+button("layout","list","list","リスト表示","",layout==="list"?"on":"");
    shown=0;
    $("content").innerHTML=hits.length?`<div id="cards" class="${api?"apiList":layout}"></div>`:'<div class="empty">該当する項目はありません。<br>条件を減らすか、別の語を試してください。</div>';
    more();
}
function more() {
    $("more")?.remove();
    if (!hits.length) return;
    const batch=hits.slice(shown,shown+30);
    $("cards").insertAdjacentHTML("beforeend",batch.map(r=>r.api?apiRow(r.item,r.api,r.hits,true):card(r)).join(""));
    shown+=batch.length;
    if (shown<hits.length) $("content").insertAdjacentHTML("beforeend",`<button id="more" data-action="more">さらに表示（残り ${hits.length-shown} 件）</button>`);
}
async function copy(value) {
    try { await navigator.clipboard.writeText(value); }
    catch {
        const field=document.createElement("textarea");
        field.value=value;
        document.body.append(field);
        field.select();
        const done=document.execCommand("copy");
        field.remove();
        if (!done) { prompt("選択してコピーしてください",value); return; }
    }
    toast("コピーしました");
}
function suggestionsForInput() {
    const value=$("q").value;
    const term=normalize(value.split(/\s+/).at(-1));
    const choices=term ? suggestions.filter(s=>normalize(s).startsWith(term)&&normalize(s)!==term).slice(0,5) : [];
    $("suggestions").innerHTML=choices.map(s=>button("suggest",value.slice(0,value.length-value.split(/\s+/).at(-1).length)+s,"search",s,s)).join("");
    $("suggestions").hidden=!choices.length;
}
$("q").oninput=()=>{update(); suggestionsForInput();};
$("q").onkeydown=e=>{
    if (e.isComposing) return;
    if (e.key==="Enter") {
        remember(); sidebar(); $("suggestions").hidden=true;
        if (e.ctrlKey) $("content").querySelector("a")?.click();
    }
    if (e.key==="ArrowDown"&&!$("suggestions").hidden) {e.preventDefault(); $("suggestions").firstChild.focus();}
};
$("advanced").onclick=()=>filters($("filters").hidden);
$("menu").onclick=()=>document.body.classList.toggle("open");
$("close").onclick=()=>$("info").close();
$("reset").onclick=()=>go({page},true);
for (const k of [...controls,"fuzzy"]) $(k).onchange=update;
document.addEventListener("change", e=>{
    if(e.target.id==="addCompare"&&e.target.value) toggle("compare",e.target.value);
});
function toggle(k,id) {
    const saved=lists[k], i=saved.indexOf(id);
    if(i<0) saved.push(id); else saved.splice(i,1);
    save(k,saved);
    sidebar();
    if (page==="compare" && k==="compare") replaceURL({selection:"",group:""});
    if(page==="compare"&&!active) compare();
    else if(page==="favorites" && k==="favorites"&&!active) render();
    else document.querySelectorAll(`[data-action="${k}"]`).forEach(b=>{
        if(b.dataset.id===id) b.outerHTML=k==="compare"?compareBtn(byId.get(id)):star(byId.get(id));
    });
}
document.addEventListener("click",e=>{
    const b=e.target.closest("[data-action]");
    if (!e.target.closest("#box")) $("suggestions").hidden=true;
    if (!e.target.closest("#sidebar,#menu")) document.body.classList.remove("open");
    if (e.target.closest("#content a")) remember();
    if(!b) return;
    const {action,id}=b.dataset;
    switch(action) {
        case "page":
            if(id==="api"||id==="all") go({page:id,id:"",api:"",group:""});
            else go({page:id},true);
            break;
        case "back": go({id:"",api:""}); break;
        case "favorites": case "compare": toggle(action,id); break;
        case "group": lists.compare=[...groups.find(g=>g.title===id).ids]; save("compare",lists.compare);
            go({page:"compare",group:id},true); render(); break;
        case "clearCompare": lists.compare=[]; save("compare",[]); go({page:"compare"},true);render();break;
        case "clearRecent": lists.recent=[];save("recent",[]);render();break;
        case "clearSearch": searches=[];save("searches",[]);sidebar();break;
        case "category": go({category:id,id:"",api:"",page:page==="compare"?"all":page});break;
        case "search": case "suggest":
            $("q").value=id; remember(); $("suggestions").hidden=true;
            go({q:id,page:page==="api"?"api":"all",id:"",api:""}); break;
        case "layout": layout=id;save("layout",id);render();break;
        case "include": copy(byId.get(id).include); break;
        case "fixed": copy(sourceURL(byId.get(id)));break;
        case "live": copy(sourceURL(byId.get(id),data.branch));break;
        case "copySource": copy(byId.get(id).source);break;
        case "copy": copy(b.closest(".code").querySelector("code").textContent);break;
        case "share": copy(data.reference+(page==="compare" ? url({selection:lists.compare.join(",")}) : location.hash));break;
        case "more": more();break;
        case "theme": theme(!document.documentElement.classList.contains("dark"));save("dark",document.documentElement.classList.contains("dark"));break;
        case "info":
            $("infoBody").innerHTML=`<h2>${offline?"オフライン固定版":"Pages 版"}</h2>
            <code>${revision}</code>
            ${localEdits?"<p>* 未コミットのヘッダを含みます。表示中の SHA は変更前の基準です。</p>":""}<p>コミット日時　${esc(data.date)}<br>生成日時　${esc(data.built)}<br>ソース公開日時　${esc(data.published||"未取得（公開履歴を確認）")}</p>
            <p>「登録あり」は検証コードの存在を示します。成功・未通過は生成時の verify-helper の記録です。</p>
            <p>コンテスト前に公開状況と大会規則を確認してください。コミット日時は公開日時を保証しません。</p>
            <p><kbd>/</kbd> 検索　<kbd>Ctrl K</kbd> 検索　<kbd>Enter</kbd> 履歴に保存　<kbd>Ctrl Enter</kbd> 先頭を開く　<kbd>Esc</kbd> 閉じる</p>`;
            $("info").showModal(); break;
    }
});
document.addEventListener("keydown",e=>{
    if (e.isComposing||$("info").open) return;
    if ((e.key==="/"&&e.target!==$("q"))||((e.ctrlKey||e.metaKey)&&e.key==="k")) {
        e.preventDefault();
        if($("finder").hidden) {go({page:"all"},true); window.addEventListener("hashchange",()=>$("q").focus(),{once:true});}
        else { $("q").focus(); $("q").select(); }
    } else if(e.key==="Escape") {
        if(!$("suggestions").hidden) $("suggestions").hidden=true;
        else if(active) go({id:"",api:""});
        document.body.classList.remove("open");
    }
});
window.addEventListener("hashchange",readState);
readState();
