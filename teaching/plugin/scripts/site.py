"""Build the static site from topic folders. Deterministic; no model is called.

Usage: python <plugin>/scripts/site.py [<workspace>]   (default: the current folder)
Only lessons with complete gate evidence are built in. Each lesson shows its source
stamp and state, and warns by itself when its last freshness check is too old.
"""
from __future__ import annotations

import html
import json
import shutil
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import teach  # noqa: E402

REQUIRED_GATES = {"lesson": ["script", "scene", "build"], "note": ["script"]}
STATE_LABEL = {"current": "Current", "under-review": "Under review", "partly-outdated": "Partly outdated",
               "quarantine-pending": "Quarantined", "quarantined": "Quarantined", "withdrawn": "Withdrawn"}

CSS = """
:root{--bg:#efefec;--panel:#ffffff;--ink:#111111;--muted:#6d6d6d;--line:#e1e1df;--accent:#ffcc00;--ok:#0b7a3b;--warn:#8a5a00;--bad:#d92d20;--chip:#f3f3f0;color-scheme:light}
*{box-sizing:border-box}html,body{margin:0;height:100%}
body{background:var(--bg);color:var(--ink);font:15px/1.5 "Segoe UI",system-ui,-apple-system,Arial,sans-serif}
a{color:inherit}h1,h2,h3{margin:0;line-height:1.2;text-wrap:balance}
.wrap{max-width:980px;margin:0 auto;padding:40px max(20px,env(safe-area-inset-right)) 64px max(20px,env(safe-area-inset-left))}
.eyebrow{font-size:12px;letter-spacing:.08em;text-transform:uppercase;color:var(--muted)}
.lead{color:var(--muted);max-width:62ch;margin:10px 0 28px}
.cards{display:grid;gap:14px;grid-template-columns:repeat(auto-fill,minmax(260px,1fr))}
.card{display:block;background:var(--panel);border:1px solid var(--line);border-left:6px solid var(--accent);border-radius:4px;padding:18px;text-decoration:none}
.card:hover{border-color:var(--ink)}.card h3{font-size:17px;margin-bottom:6px}.card p{margin:0;color:var(--muted);font-size:14px}
.meta{display:flex;flex-wrap:wrap;gap:6px;margin-top:12px}
.chip{background:var(--chip);border-radius:999px;padding:2px 10px;font-size:12px;color:var(--muted);white-space:nowrap}
.chip.ok{color:var(--ok)}.chip.warn{color:var(--warn)}.chip.bad{color:var(--bad)}
/* the course shell: a dark bar (course, lessons as tabs) and a slim source stamp above the lesson,
   which brings its own steps and panels */
.shell{display:grid;grid-template-columns:auto minmax(0,1fr);grid-template-rows:48px auto auto minmax(0,1fr);height:100vh;background:var(--ink)}
.side,.main{display:contents}
.side header{grid-column:1;grid-row:1;display:flex;align-items:center;padding:0 8px 0 18px;color:#fff}
.side header>div{display:flex;align-items:center;gap:14px}
.side header a{font-size:12.5px;color:#bdbdbd;text-decoration:none;white-space:nowrap}
.side header h1{font-size:15px;font-weight:700;white-space:nowrap}
.side nav{grid-column:2;grid-row:1;display:flex;align-items:stretch;gap:2px;overflow-x:auto;scrollbar-width:none;padding:0 8px;min-width:0}
.side nav::-webkit-scrollbar{display:none}
.side nav a{flex:0 1 auto;min-width:0;display:flex;gap:8px;align-items:center;padding:0 14px;text-decoration:none;font-size:13.5px;color:#cfcfcf;white-space:nowrap;border-top:3px solid transparent;border-bottom:3px solid transparent}
.side nav a[aria-current=true]{flex-shrink:0}
.side nav a .n{flex:none;font-size:12px;color:#8c8c8c}
.side nav a[aria-current=true]{color:#fff;font-weight:600;border-bottom-color:var(--accent)}
.side nav a[aria-current=true] .n{color:var(--accent)}
.side nav a.done .n::after{content:" \\2713";color:var(--accent)}
.side nav .sec,.side footer{display:none}
button{font:inherit;color:inherit;background:var(--chip);border:1px solid var(--line);border-radius:6px;padding:5px 10px;cursor:pointer}
.side nav a span:last-child{min-width:0;max-width:270px;overflow:hidden;text-overflow:ellipsis}
.stamp{grid-column:1/-1;grid-row:2;display:flex;gap:10px;align-items:center;padding:5px 18px;font-size:12.5px;min-width:0;background:var(--panel);border-bottom:1px solid var(--line)}
.stamp .grow{flex:1;min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;color:var(--muted)}
.stamp button{background:var(--ink);border:0;color:#fff;font-weight:600;font-size:12.5px;padding:4px 12px;white-space:nowrap}
#banner{grid-column:1/-1;grid-row:3}
.banner{padding:10px 16px;font-size:14px;border-bottom:1px solid var(--line);background:var(--panel)}
.banner.warn{background:color-mix(in srgb,var(--warn) 14%,var(--panel))}.banner.bad{background:color-mix(in srgb,var(--bad) 14%,var(--panel))}
.stage{grid-column:1/-1;grid-row:4;min-height:0;position:relative;background:var(--bg)}
.stage iframe,.stage video{position:absolute;inset:0;width:100%;height:100%;border:0;background:var(--bg)}
.stage video{object-fit:contain;background:#000}
.notice{max-width:60ch;margin:12vh auto;padding:0 20px}
.drawer{position:absolute;inset:0;background:var(--bg);overflow:auto;padding:22px max(18px,env(safe-area-inset-right)) 40px max(18px,env(safe-area-inset-left))}
.drawer h2{font-size:18px;margin-bottom:6px}.drawer h3{font-size:14px;margin:22px 0 8px}
.src{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:12px 14px;margin:8px 0;max-width:80ch}
.src code{font-size:12px;color:var(--muted)}.src blockquote{margin:8px 0 6px;padding-left:10px;border-left:3px solid var(--line);color:var(--muted);font-size:13px;white-space:pre-wrap;overflow-wrap:anywhere}
.quiz details{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:10px 14px;margin:8px 0;max-width:80ch}
.quiz summary{cursor:pointer;font-weight:600}
.menu{display:none}
@media (max-width:820px){.shell{grid-template-columns:minmax(0,1fr);grid-template-rows:44px 40px auto auto minmax(0,1fr)}
.side header,.side nav,.stamp,#banner,.stage{grid-column:1}.side header{grid-row:1}.side nav{grid-row:2}
.stamp{grid-row:3;padding:6px 14px}.stamp .grow{white-space:normal}#banner{grid-row:4}.stage{grid-row:5}}
"""

THEME_JS = ""   # one light theme: the lessons are light only, so the site has no dark switch

SHELL_JS = """
(function(){
var D=window.COURSE,stage=document.getElementById('stage'),stamp=document.getElementById('stamp'),ban=document.getElementById('banner');
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function done(){try{return JSON.parse(localStorage.getItem('teach:done:'+D.id)||'[]')}catch(e){return[]}}
function mark(slug){var d=done();if(d.indexOf(slug)<0){d.push(slug);try{localStorage.setItem('teach:done:'+D.id,JSON.stringify(d))}catch(e){}}}
function days(a){return Math.floor((Date.now()-new Date(a+'T00:00:00').getTime())/864e5)}
function cur(){var h=location.hash.replace('#','');return D.items.filter(function(i){return i.slug===h})[0]||D.items[0]}
function sourcesHtml(it){var h='<div class="drawer"><button onclick="showLesson()">Back to the lesson</button><h2 style="margin-top:16px">Sources for: '+esc(it.title)+'</h2><p class="lead" style="margin:6px 0 0">Every fact in this lesson rests on a statement taken from the documentation. Each one is listed with the exact passage it came from.</p>';
it.steps.forEach(function(st,i){if(!st.cites.length)return;h+='<h3>Step '+(i+1)+': '+esc(st.title)+'</h3>';st.cites.forEach(function(c){h+='<div class="src"><code>'+esc(c.id)+' r'+c.revision+' - '+esc(c.source_id)+' '+esc(c.source_version)+' - '+esc(c.heading)+'</code><div>'+esc(c.text)+'</div><blockquote>'+esc(c.quote)+'</blockquote><a href="'+esc(c.url)+'" target="_blank" rel="noopener">Open the source page</a></div>'})});
if(it.quiz&&it.quiz.length){h+='<div class="quiz"><h3>Check yourself</h3>';it.quiz.forEach(function(q){h+='<details><summary>'+esc(q.q)+'</summary><p>'+esc(q.a)+'</p></details>'});h+='</div>'}
return h+'</div>'}
window.showSources=function(){stage.insertAdjacentHTML('beforeend',sourcesHtml(cur()))};
window.showLesson=function(){var d=stage.querySelector('.drawer');if(d)d.remove()};
function render(){var it=cur();
document.querySelectorAll('#nav a').forEach(function(a){a.setAttribute('aria-current',a.dataset.slug===it.slug);a.classList.toggle('done',done().indexOf(a.dataset.slug)>=0)});
var age=it.checked?days(it.checked):null,stale=age!==null&&age>D.max_age_days,state=it.state;
if(state==='current'&&stale)state='under-review';
var cls=state==='current'?'ok':(state.indexOf('quarantin')===0||state==='withdrawn'?'bad':'warn');
stamp.innerHTML=it.kind==='video'?'<span class="grow">Course introduction video. It summarises the lessons and states no facts of its own.</span>':
'<span class="chip '+cls+'">'+esc(D.labels[state]||state)+'</span><span class="grow">Built from '+esc(D.source_name)+' '+esc(it.versions.join(', '))+' &middot; sources last checked '+esc(it.checked)+'</span><button onclick="showSources()">Sources and quiz</button>';
var msg='';
if(it.kind!=='video'){
if(stale)msg='<div class="banner warn">Freshness not confirmed since '+esc(it.checked)+'. The sources have not been checked for '+age+' days. This lesson may be out of date.</div>';
else if(state==='under-review')msg='<div class="banner warn">A newer version of the source exists and has not been compared yet. This lesson may be out of date.</div>';
if(state==='partly-outdated')msg='<div class="banner warn">The source has changed for part of this lesson (statements: '+esc(it.changed.join(', '))+'). The rest is unchanged. Open Sources to see the passages.</div>'}
ban.innerHTML=msg;
if(it.kind==='video')stage.innerHTML='<video controls preload="metadata" src="'+esc(it.file)+'"></video>';
else if(state.indexOf('quarantin')===0||state==='withdrawn')stage.innerHTML='<div class="notice"><h2>This lesson is not available</h2><p>The documentation it was built from has changed in a way that makes it wrong (statements: '+esc(it.changed.join(', '))+'). It is hidden until it has been refreshed and checked again.</p><p><button onclick="showSources()">See the affected sources</button></p></div>';
else{stage.innerHTML='<iframe title="'+esc(it.title)+'" src="'+esc(it.file)+'"></iframe>';mark(it.slug)}
document.title=it.title+' - '+D.title}
addEventListener('hashchange',render);render();
})();
"""


def page(title: str, body: str, extra_js: str = "") -> str:
    return (f"<!doctype html><html lang=\"en\"><head><meta charset=\"utf-8\">"
            f"<meta name=\"viewport\" content=\"width=device-width,initial-scale=1,viewport-fit=cover\">"
            f"<title>{html.escape(title)}</title><style>{CSS}</style><script>{THEME_JS}</script></head>"
            f"<body>{body}<script>{extra_js}</script></body></html>")


def gates_ok(folder: Path, kind: str) -> bool:
    f = folder / "gates.json"
    if not f.exists():
        return False
    gates = teach.read_json(f)
    return all(gates.get(g, {}).get("passed") is True for g in REQUIRED_GATES[kind])


def sources_checked(topic: Path, folder: Path, built: dict) -> str:
    """When the lesson's sources were last checked: at check-script, or at a later freshness check that
    found everything the lesson rests on unchanged (evaluation/freshness.json)."""
    fresh = topic / "evaluation" / "freshness.json"
    key = str(folder.relative_to(topic)).replace("\\", "/")
    later = teach.read_json(fresh).get("lessons", {}).get(key, {}).get("checked", "") if fresh.exists() else ""
    return max(built.get("checked", ""), later)


def source_link(meta: dict, version: str, file: str) -> str:
    """A source's address from topic.yaml: `source_url` with {version} and {file}, or, for a topic whose
    sources come from several sites, "{url}" filled from the `sources` map (file name -> address)."""
    return meta["source_url"].format(version=version, file=file, url=(meta.get("sources") or {}).get(file, "#"))


def lesson_item(topic: Path, meta: dict, folder: Path, statements: dict, file_rel: str) -> dict:
    script = teach.read_json(folder / "script.json")
    built = script.get("built_from", {})
    state = teach.lesson_state(built, statements)
    forced = (teach.read_json(folder / "gates.json")).get("state")
    files = {r["source_id"]: r["file"] for r in teach.register_rows(topic)}

    def cite(cid: str) -> dict:
        s = statements.get(cid)
        if s is None:
            return {"id": cid, "revision": 0, "text": "(statement no longer in the bundle)", "source_id": "",
                    "source_version": "", "heading": "", "quote": "", "url": "#"}
        url = source_link(meta, s["source_version"], files.get(s["source_id"], ""))
        return {"id": cid, "revision": s["revision"], "text": s["text"], "source_id": s["source_id"],
                "source_version": s["source_version"], "heading": s["locator"]["heading"],
                "quote": s["locator"]["quote"], "url": url}

    return {"slug": folder.name, "title": script["title"], "kind": "lesson", "file": file_rel,
            "state": forced or state["state"], "changed": state["changed"] + state["unchecked"],
            "versions": built.get("source_versions", []), "checked": sources_checked(topic, folder, built),
            "steps": [{"title": st["title"], "cites": [cite(c) for c in st.get("cites", [])]}
                      for st in script["steps"]],
            "quiz": script.get("check_questions", [])}


def build_course(root: Path, topic: Path, meta: dict, course_dir: Path, out: Path, statements: dict,
                 max_age: int) -> dict | None:
    course = teach.read_json(course_dir / "course.json")
    items, left_out = [], []
    dest = out / topic.name / course_dir.name
    (dest / "lessons").mkdir(parents=True, exist_ok=True)
    video = course_dir / course.get("video", "intro.mp4")
    if course.get("video") and video.exists():
        shutil.copyfile(video, dest / video.name)
        items.append({"slug": "introduction", "title": "Course introduction", "kind": "video", "file": video.name,
                      "state": "current", "changed": [], "versions": [], "checked": "", "steps": [], "quiz": []})
    for slug in course["lessons"]:
        folder = course_dir / "lessons" / slug
        built = sorted((folder / "page" / "dist").glob("*.html")) if (folder / "page" / "dist").exists() else []
        if not gates_ok(folder, "lesson") or not built:
            left_out.append(slug)
            continue
        shutil.copyfile(built[0], dest / "lessons" / f"{slug}.html")
        items.append(lesson_item(topic, meta, folder, statements, f"lessons/{slug}.html"))
    if not items:
        return None
    data = {"id": f"{topic.name}/{course_dir.name}", "title": course["title"], "source_name": meta["source_name"],
            "max_age_days": max_age, "labels": STATE_LABEL, "items": items}
    nav = "".join(
        f'<a href="#{i["slug"]}" data-slug="{i["slug"]}" title="{html.escape(i["title"])}"><span class="n">{"&#9654;" if i["kind"] == "video" else n}</span>'
        f'<span>{html.escape(i["title"])}</span></a>'
        for n, i in enumerate(items, 0 if items[0]["kind"] == "video" else 1))
    body = (f'<div class="shell"><aside class="side" id="side"><header><div><a href="../index.html">&larr; {html.escape(meta["title"])}</a>'
            f'<h1>{html.escape(course["title"])}</h1></div><button class="menu" onclick="document.getElementById(\'side\').classList.toggle(\'open\')">Lessons</button></header>'
            f'<nav id="nav" onclick="document.getElementById(\'side\').classList.remove(\'open\')"><div class="sec">{html.escape(course.get("level", ""))} course</div>{nav}</nav>'
            f'<footer><span>Version {html.escape(str(course.get("version", "1.0")))}</span></footer></aside>'
            f'<main class="main"><div class="stamp" id="stamp"></div><div id="banner"></div><div class="stage" id="stage"></div></main></div>')
    js = "window.COURSE=" + json.dumps(data).replace("</", "<\\/") + ";" + SHELL_JS
    (dest / "index.html").write_text(page(course["title"], body, js), encoding="utf-8")
    worst = "current"
    for i in items:
        if i["state"] != "current":
            worst = i["state"]
    return {"dir": course_dir.name, "title": course["title"], "summary": course.get("summary", ""),
            "level": course.get("level", ""), "count": sum(1 for i in items if i["kind"] == "lesson"),
            "left_out": left_out, "state": worst}


def build_note(topic: Path, meta: dict, folder: Path, out: Path, statements: dict) -> dict | None:
    if not gates_ok(folder, "note"):
        return None
    script = teach.read_json(folder / "script.json")
    built = script.get("built_from", {})
    state = teach.lesson_state(built, statements)["state"]
    cls = "ok" if state == "current" else "warn"
    parts = [f'<div class="wrap"><a class="eyebrow" href="../index.html">&larr; {html.escape(meta["title"])}</a>'
             f'<h1 style="margin:14px 0 8px">{html.escape(script["title"])}</h1>'
             f'<div class="meta"><span class="chip {cls}">{STATE_LABEL[state]}</span><span class="chip">Note</span>'
             f'<span class="chip">Built from {html.escape(meta["source_name"])} {html.escape(", ".join(built.get("source_versions", [])))}</span>'
             f'<span class="chip">Sources last checked {html.escape(sources_checked(topic, folder, built))}</span></div>'
             f'<p class="lead"><strong>{html.escape(script["question"])}</strong></p>']
    if script.get("why"):   # the reason line (plan 14, A1): why this matters, and what the reader can do after
        parts.append(f'<p><strong>Why:</strong> {html.escape(script["why"])}</p>'
                     f'<p><strong>After this you can:</strong> {html.escape(script.get("after_this_you_can", ""))}</p>')
    for st in script["steps"]:
        refs = " ".join(f'<span class="chip" title="{html.escape(statements[c]["text"]) if c in statements else ""}">{c}</span>'
                        for c in st.get("cites", []))
        paras = "".join(f"<p>{inline(p)}</p>" for p in st["body"])
        ill = f'<p class="src"><span class="eyebrow">Illustration, not a fact from the source</span><br>{inline(st["illustration"])}</p>' if st.get("illustration") else ""
        parts.append(f'<h2 style="font-size:18px;margin-top:26px">{html.escape(st["title"])}</h2>{paras}{ill}<div class="meta">{refs}</div>')
    parts.append("</div>")
    dest = out / topic.name / "notes"
    dest.mkdir(parents=True, exist_ok=True)
    (dest / f"{folder.name}.html").write_text(page(script["title"], "".join(parts)), encoding="utf-8")
    return {"slug": folder.name, "title": script["title"], "question": script["question"], "state": state}


def inline(text: str) -> str:
    import re
    return re.sub(r"`([^`]+)`", r"<code>\1</code>", html.escape(text))


def build(root: Path) -> None:
    out = root / "site"
    if out.exists():
        shutil.rmtree(out)
    out.mkdir()
    topics = []
    for topic_file in sorted(root.glob("*/topic.yaml")):
        topic = topic_file.parent
        meta = yaml.safe_load(topic_file.read_text(encoding="utf-8"))
        profile = yaml.safe_load((topic / "profile.yaml").read_text(encoding="utf-8"))
        statements = teach.load_bundle(topic)["statements"]
        courses = [c for c in (build_course(root, topic, meta, d.parent, out, statements,
                                            profile["freshness"]["max_age_days"])
                               for d in sorted(topic.glob("courses/*/course.json"))) if c]
        notes = [n for n in (build_note(topic, meta, d.parent, out, statements)
                             for d in sorted(topic.glob("notes/*/script.json"))) if n]
        chip = lambda s: f'<span class="chip {"ok" if s == "current" else "warn"}">{STATE_LABEL.get(s, s)}</span>'
        cards = "".join(
            f'<a class="card" href="{c["dir"]}/index.html"><h3>{html.escape(c["title"])}</h3><p>{html.escape(c["summary"])}</p>'
            f'<div class="meta">{chip(c["state"])}<span class="chip">{c["count"]} lessons</span><span class="chip">{html.escape(c["level"])}</span></div></a>'
            for c in courses)
        note_cards = "".join(
            f'<a class="card" href="notes/{n["slug"]}.html"><h3>{html.escape(n["title"])}</h3><p>{html.escape(n["question"])}</p>'
            f'<div class="meta">{chip(n["state"])}<span class="chip">Note</span></div></a>' for n in notes)
        body = (f'<div class="wrap"><a class="eyebrow" href="../index.html">&larr; All topics</a>'
                f'<h1 style="margin:14px 0 0">{html.escape(meta["title"])}</h1><p class="lead">{html.escape(meta["description"])}</p>'
                f'<h2 style="font-size:16px;margin-bottom:12px">Courses</h2><div class="cards">{cards or "<p>None published yet.</p>"}</div>'
                f'<h2 style="font-size:16px;margin:30px 0 12px">Notes</h2><div class="cards">{note_cards or "<p>None published yet.</p>"}</div>'
                f'<p class="lead" style="margin-top:34px;font-size:13px">{len(statements)} statements in the knowledge bundle, each tied to an exact passage of {html.escape(meta["source_name"])}.</p></div>')
        (out / topic.name).mkdir(exist_ok=True)
        (out / topic.name / "index.html").write_text(page(meta["title"], body), encoding="utf-8")
        topics.append((topic.name, meta, len(courses), len(notes)))
        for c in courses:
            if c["left_out"]:
                print(f"left out of {c['dir']} (incomplete gate evidence or no build): {c['left_out']}")
    cards = "".join(
        f'<a class="card" href="{name}/index.html"><h3>{html.escape(meta["title"])}</h3><p>{html.escape(meta["description"])}</p>'
        f'<div class="meta"><span class="chip">{nc} courses</span><span class="chip">{nn} notes</span></div></a>'
        for name, meta, nc, nn in topics)
    body = (f'<div class="wrap"><div class="eyebrow">Learning library</div><h1 style="margin:10px 0 0">Topics</h1>'
            f'<p class="lead">Every lesson here is built from a named version of its source, and says so.</p>'
            f'<div class="cards">{cards}</div></div>')
    (out / "index.html").write_text(page("Learning library", body), encoding="utf-8")
    (out / ".nojekyll").write_text("", encoding="utf-8")
    print(f"site built: {len(topics)} topics -> {out}")


if __name__ == "__main__":
    build(Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve())
