#!/usr/bin/env python3
"""review_page.py - build one self-contained HTML review page for generated images or audio.

Purpose
    Show the user every take of a round side by side so they can pick by eye or by ear:
    the current version next to variants A-D, images at real game size on light and dark
    ground plus enlarged, audio loudness-matched with an xN repeat button and a loop-seam
    button, a pick control and a notes field per item, and a "Copy choices" button that
    copies a plain-text summary the user pastes back into chat. Works offline: media are
    embedded as data URIs (or linked with --link), no external assets, no network.

Usage
    review_page.py manifest.json [-o art/review/maren-r2.html] [--link] [--open] [--root DIR]

Manifest (JSON; file paths are relative to the manifest's folder unless --base is given)
    {
      "title": "Example - Maren sheet, round 2",
      "round": "maren-sheet-r2",
      "instructions": "optional one line shown under the title",
      "real_size": {"desktop": 100, "phone": 36},     # default in-game heights, px
      "grounds": ["#efeae0", "#252a33"],               # light and dark ground colors
      "items": [
        {"id": "maren.sheet", "label": "Maren turnaround", "moment": "hero select",
         "kind": "image", "current": "approved/sheet-v1.png",
         "real_size": {"desktop": 100, "phone": 36},
         "variants": [{"key": "A", "file": "raw/sheet-v2-a.png", "note": "job J1, 2 credits"},
                      {"key": "B", "file": "raw/sheet-v2-b.png"}]},
        {"id": "ui.click", "label": "Button click", "kind": "audio", "moment": "every tap",
         "repeat": 6, "repeat_ms": 160, "current": "audio/approved/ui-click.mp3",
         "variants": [{"key": "A", "file": "audio/raw/ui-click-a.mp3", "gain_db": -2.5}]},
        {"id": "music.title", "label": "Title theme", "kind": "audio",
         "loop": {"loop_start": 8.0, "loop_end": 72.0},
         "variants": [{"key": "A", "file": "audio/raw/title-a.mp3"}]}
      ]
    }
    Optional, for a user who does not read English: "lang": "es" (BCP 47 tag of the
    page) and "ui": {...} with any of the keys copy ("Copy choices"), copied ("Copied"),
    instructions (the how-to-pick paragraph, "Pick one option per item, ..."),
    keep_current ("keep current"), redo ("redo"), take ("take"), note_placeholder
    ("note: what to keep, what to change"), current ("Current"), play ("Play"),
    stop_sound ("Stop sound"), silhouettes ("silhouettes at game size"). Missing keys
    keep the English text. Only visible labels change: the copied text keeps the
    English option words (take letter, "keep current", "redo") and the format
    "<id> (<label>): <pick> - <note>", so every page parses the same.
    Variant keys default to A, B, C, D ... in order. Up to 8 variants; 4 is the norm.
    Audio loudness: if a variant has gain_db (e.g. from game-audio's audio_check.py, LUFS
    based) the page applies it; otherwise, in embedded mode, the page matches RMS levels
    to the current sound (or to take A) itself - an approximation, labeled as such.

Outputs
    One HTML file (default: <manifest name>.html next to the manifest). Choices persist in
    the browser's localStorage under the round id. Rebuilding from the same inputs gives a
    byte-identical page.

Dependencies
    Python 3.9+, standard library only. No network.

Exit codes
    0 page written; 2 bad manifest or missing media file.
"""

import argparse
import base64
import json
import mimetypes
import os
import re
import sys
import webbrowser

MIME_FALLBACK = {".webp": "image/webp", ".avif": "image/avif", ".mp3": "audio/mpeg", ".m4a": "audio/mp4",
                 ".aac": "audio/aac", ".ogg": "audio/ogg", ".opus": "audio/ogg", ".wav": "audio/wav",
                 ".flac": "audio/flac", ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
                 ".gif": "image/gif", ".svg": "image/svg+xml", ".mp4": "video/mp4", ".webm": "video/webm"}
KEYS = "ABCDEFGH"
UI_KEYS = ("copy", "copied", "instructions", "keep_current", "redo", "take", "note_placeholder",
           "current", "play", "stop_sound", "silhouettes")
LANG_RE = re.compile(r"^[A-Za-z]{2,3}(-[A-Za-z0-9]{1,8})*$")


def die(msg):
    sys.stderr.write("review_page: %s\n" % msg)
    sys.exit(2)


def mime_of(path):
    ext = os.path.splitext(path)[1].lower()
    return MIME_FALLBACK.get(ext) or mimetypes.guess_type(path)[0] or "application/octet-stream"


def media_ref(path, base, out_dir, link):
    full = path if os.path.isabs(path) else os.path.join(base, path)
    if not os.path.isfile(full):
        die("media file not found: %s" % full)
    if link:
        return os.path.relpath(full, out_dir).replace(os.sep, "/"), os.path.getsize(full)
    with open(full, "rb") as fh:
        data = fh.read()
    return "data:%s;base64,%s" % (mime_of(full), base64.b64encode(data).decode("ascii")), len(data)


def build_data(manifest, base, out_dir, link):
    items = manifest.get("items")
    if not isinstance(items, list) or not items:
        die("manifest needs a non-empty 'items' list")
    default_size = manifest.get("real_size") or {"desktop": 100, "phone": 36}
    grounds = manifest.get("grounds") or ["#efeae0", "#252a33"]
    total = 0
    seen = set()
    out_items = []
    for n, it in enumerate(items):
        iid = str(it.get("id") or "").strip()
        if not iid:
            die("item %d has no id" % n)
        if iid in seen:
            die("duplicate item id %s" % iid)
        seen.add(iid)
        kind = it.get("kind", "image")
        if kind not in ("image", "audio", "video"):
            die("item %s: kind must be image, audio or video" % iid)
        variants = it.get("variants") or []
        if not variants:
            die("item %s has no variants" % iid)
        if len(variants) > len(KEYS):
            die("item %s has more than %d variants; split the round" % (iid, len(KEYS)))
        if len(variants) > 4:
            sys.stderr.write("review_page: warning: item %s has %d variants (4 is easier to judge)\n" % (iid, len(variants)))
        out = {"id": iid, "label": str(it.get("label") or iid), "moment": str(it.get("moment") or ""),
               "kind": kind, "variants": []}
        if kind == "image":
            out["real_size"] = it.get("real_size") or default_size
        if kind == "audio":
            out["repeat"] = int(it.get("repeat") or 0)
            out["repeat_ms"] = int(it.get("repeat_ms") or 160)
            if it.get("loop"):
                lp = it["loop"]
                if "loop_start" not in lp or "loop_end" not in lp:
                    die("item %s: loop needs loop_start and loop_end (seconds)" % iid)
                out["loop"] = {"loop_start": float(lp["loop_start"]), "loop_end": float(lp["loop_end"])}
        if it.get("current"):
            src, size = media_ref(it["current"], base, out_dir, link)
            total += size
            out["current"] = {"src": src, "file": it["current"], "gain_db": it.get("current_gain_db")}
        used = set()
        for k, v in enumerate(variants):
            if isinstance(v, str):
                v = {"file": v}
            key = str(v.get("key") or KEYS[k]).upper()
            if key in used:
                die("item %s: duplicate variant key %s" % (iid, key))
            used.add(key)
            src, size = media_ref(v["file"], base, out_dir, link)
            total += size
            out["variants"].append({"key": key, "src": src, "file": v["file"], "note": str(v.get("note") or ""),
                                    "gain_db": v.get("gain_db")})
        out_items.append(out)
    if not link and total > 60 * 1024 * 1024:
        sys.stderr.write("review_page: warning: %.0f MB embedded; consider --link\n" % (total / 1048576.0))
    data = {"title": str(manifest.get("title") or "Review"), "round": str(manifest.get("round") or "round"),
            "instructions": str(manifest.get("instructions") or ""), "grounds": grounds[:2] if len(grounds) >= 2 else grounds + ["#252a33"],
            "linked": bool(link), "items": out_items}
    if manifest.get("lang") is not None:
        lang = str(manifest["lang"]).strip()
        if not LANG_RE.match(lang):
            die("lang must be a BCP 47 tag such as es or pt-BR, got %r" % lang)
        data["lang"] = lang
    if manifest.get("ui") is not None:
        ui = manifest["ui"]
        if not isinstance(ui, dict):
            die("ui must be an object of label strings")
        for k in ui:
            if k not in UI_KEYS:
                die("ui key %r unknown; allowed: %s" % (k, ", ".join(UI_KEYS)))
        data["ui"] = dict((k, str(v)) for k, v in ui.items() if v not in (None, ""))
    return data


PAGE = r"""<!DOCTYPE html>
<html lang="__LANG__">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITLE__</title>
<style>
:root{--bg:#f6f5f2;--fg:#1d1f24;--muted:#6b6f78;--card:#fff;--line:#e2dfd8;--accent:#2f6fde}
*{box-sizing:border-box}
body{margin:0;font:15px/1.45 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;background:var(--bg);color:var(--fg)}
header{position:sticky;top:0;z-index:5;background:var(--bg);padding:14px 20px;border-bottom:1px solid var(--line);display:flex;flex-wrap:wrap;gap:10px;align-items:center}
header h1{font-size:18px;margin:0 12px 0 0}
header .sp{flex:1}
button{font:inherit;padding:6px 12px;border-radius:8px;border:1px solid #c9c5bb;background:#fff;cursor:pointer}
button.primary{background:var(--accent);border-color:var(--accent);color:#fff}
main{padding:16px 20px 80px;max-width:1500px;margin:0 auto}
.note{color:var(--muted);font-size:13px}
.item{background:var(--card);border-radius:12px;padding:16px;margin:0 0 18px;box-shadow:0 1px 3px rgba(0,0,0,.06)}
.item h2{font-size:16px;margin:0}
.item .meta{color:var(--muted);font-size:13px;margin:2px 0 12px}
.row{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:14px}
.col{border-radius:10px;padding:10px;background:#faf9f6}
.col.cur{background:#eef1f6}
.col h3{font-size:14px;margin:0 0 6px;display:flex;justify-content:space-between;gap:6px}
.big{width:100%;max-height:420px;object-fit:contain;background:repeating-conic-gradient(#ddd 0 25%,#fff 0 50%) 0 0/16px 16px;border-radius:6px;cursor:zoom-in}
.sizes{display:flex;gap:6px;margin-top:8px;flex-wrap:wrap}
.ground{display:flex;align-items:flex-end;gap:8px;padding:8px;border-radius:6px;min-height:40px}
.ground img{display:block}
.sil .ground img{filter:brightness(0)}
.lbl{font-size:11px;color:var(--muted);margin-top:4px}
.audio-ctl{display:flex;gap:6px;flex-wrap:wrap;margin:6px 0}
.gain{font-size:11px;color:var(--muted)}
.pick{display:flex;flex-wrap:wrap;gap:8px 14px;margin-top:12px;padding-top:10px;border-top:1px solid var(--line)}
.pick label{cursor:pointer}
textarea{width:100%;min-height:44px;margin-top:8px;font:inherit;padding:6px;border-radius:8px;border:1px solid #c9c5bb}
#out{width:100%;min-height:160px;font:13px/1.4 ui-monospace,Menlo,monospace}
.zoom{position:fixed;inset:0;background:rgba(0,0,0,.85);display:none;align-items:center;justify-content:center;z-index:10;cursor:zoom-out}
.zoom img{max-width:96vw;max-height:96vh;image-rendering:auto}
.zoom.on{display:flex}
</style>
</head>
<body>
<header>
  <h1 id="ttl"></h1><span class="note" id="rnd"></span><span class="sp"></span>
  <label class="note"><input type="checkbox" id="silh"> <span id="silt">silhouettes at game size</span></label>
  <button id="stop">Stop sound</button>
  <button class="primary" id="copy">Copy choices</button>
</header>
<main>
  <p class="note" id="instr"></p>
  <p class="note" id="help">Pick one option per item, write what to change in the note if you choose "redo", then press <b>Copy choices</b> and paste the text into the chat. Your picks stay in this browser if you reload.</p>
  <div id="items"></div>
  <h2 style="font-size:16px">Choices (copied text)</h2>
  <textarea id="out" readonly></textarea>
</main>
<div class="zoom" id="zoom"><img alt=""></div>
<script type="application/json" id="data">__DATA__</script>
<script>
(function(){
"use strict";
var D=JSON.parse(document.getElementById("data").textContent);
var U={copy:"Copy choices",copied:"Copied",keep_current:"keep current",redo:"redo",take:"take",note_placeholder:"note: what to keep, what to change",current:"Current",play:"Play",stop_sound:"Stop sound",silhouettes:"silhouettes at game size"};
if(D.ui){for(var uk in D.ui)U[uk]=D.ui[uk];
  if(D.ui.instructions)document.getElementById("help").textContent=D.ui.instructions;
  document.getElementById("copy").textContent=U.copy;document.getElementById("stop").textContent=U.stop_sound;document.getElementById("silt").textContent=U.silhouettes}
function cap(t){return t.charAt(0).toUpperCase()+t.slice(1)}
var KEY="review:"+D.round;
var saved={};try{saved=JSON.parse(localStorage.getItem(KEY)||"{}")}catch(e){saved={}}
function save(){try{localStorage.setItem(KEY,JSON.stringify(saved))}catch(e){}}
function el(t,a,txt){var e=document.createElement(t);if(a)for(var k in a){if(k==="class")e.className=a[k];else e.setAttribute(k,a[k])}if(txt!=null)e.textContent=txt;return e}
document.title=D.title;document.getElementById("ttl").textContent=D.title;
document.getElementById("rnd").textContent="round: "+D.round;
document.getElementById("instr").textContent=D.instructions||"";
var zoom=document.getElementById("zoom");zoom.onclick=function(){zoom.classList.remove("on")};
document.getElementById("silh").onchange=function(){document.body.classList.toggle("sil",this.checked)};

/* ---------- audio ---------- */
var AC=null,playing=[],buffers={},gains={};
function ctx(){if(!AC){AC=new (window.AudioContext||window.webkitAudioContext)()}if(AC.state!=="running")AC.resume();return AC}
function stopAll(){playing.forEach(function(s){try{s.stop()}catch(e){}});playing=[];document.querySelectorAll("audio").forEach(function(a){a.pause()})}
document.getElementById("stop").onclick=stopAll;
function rms(buf){var sum=0,n=0;for(var c=0;c<buf.numberOfChannels;c++){var d=buf.getChannelData(c);for(var i=0;i<d.length;i+=4){sum+=d[i]*d[i];n++}}return Math.sqrt(sum/Math.max(1,n))||1e-9}
function decode(src){if(buffers[src])return buffers[src];buffers[src]=fetch(src).then(function(r){return r.arrayBuffer()}).then(function(ab){return new Promise(function(ok,bad){ctx().decodeAudioData(ab,ok,bad)})});return buffers[src]}
function play(src,offset,dur,when){var c=ctx();return decode(src).then(function(b){var s=c.createBufferSource();s.buffer=b;var g=c.createGain();g.gain.value=Math.pow(10,(gains[src]||0)/20);s.connect(g).connect(c.destination);var t=c.currentTime+(when||0)+0.02;if(dur)s.start(t,offset||0,dur);else s.start(t,offset||0);playing.push(s);return s})}
function matchLevels(item,labels){
  var srcs=[];if(item.current)srcs.push(item.current);item.variants.forEach(function(v){srcs.push(v)});
  var explicit=srcs.some(function(s){return s.gain_db!=null});
  if(explicit){srcs.forEach(function(s,i){gains[s.src]=s.gain_db||0;if(labels[i])labels[i].textContent="gain "+(s.gain_db||0).toFixed(1)+" dB (from manifest)"});return}
  if(D.linked){labels.forEach(function(l){l.textContent="levels not matched (linked mode)"});return}
  Promise.all(srcs.map(function(s){return decode(s.src)})).then(function(bufs){
    var ref=rms(bufs[0]);
    bufs.forEach(function(b,i){var db=20*Math.log10(ref/rms(b));db=Math.max(-24,Math.min(12,db));gains[srcs[i].src]=db;labels[i].textContent="matched "+(db>=0?"+":"")+db.toFixed(1)+" dB (RMS, approx.)"});
  }).catch(function(){labels.forEach(function(l){l.textContent="could not decode for level matching"})});
}
function audioCol(item,m,labels){
  var box=el("div",{"class":"audio-ctl"});
  if(D.linked){var a=el("audio",{controls:"",preload:"none",src:m.src});box.appendChild(a);return box}
  var b=el("button",null,U.play);b.onclick=function(){stopAll();play(m.src)};box.appendChild(b);
  if(item.repeat>1){var r=el("button",null,"×"+item.repeat);r.title="play it the way the game repeats it";r.onclick=function(){stopAll();for(var i=0;i<item.repeat;i++)play(m.src,0,null,i*item.repeat_ms/1000)};box.appendChild(r)}
  if(item.loop){var s=el("button",null,"Loop seam");s.title="last 4 s before the loop end, then the jump back to the loop start";s.onclick=function(){stopAll();var L=item.loop,pre=Math.min(4,L.loop_end);play(m.src,L.loop_end-pre,pre,0);play(m.src,L.loop_start,4,pre)};box.appendChild(s)}
  var g=el("div",{"class":"gain"},"");labels.push(g);box.appendChild(g);
  return box;
}
/* ---------- images ---------- */
function imageCol(item,m){
  var frag=document.createDocumentFragment();
  var big=el("img",{"class":"big",src:m.src,alt:item.label});big.onclick=function(){zoom.querySelector("img").src=m.src;zoom.classList.add("on")};frag.appendChild(big);
  var sizes=el("div",{"class":"sizes"});
  D.grounds.forEach(function(gc){var gr=el("div",{"class":"ground"});gr.style.background=gc;
    Object.keys(item.real_size).forEach(function(name){var h=item.real_size[name];var im=el("img",{src:m.src,alt:""});im.style.height=h+"px";im.title=name+" "+h+" px";gr.appendChild(im)});
    sizes.appendChild(gr)});
  frag.appendChild(sizes);
  frag.appendChild(el("div",{"class":"lbl"},"in-game heights: "+Object.keys(item.real_size).map(function(k){return k+" "+item.real_size[k]+" px"}).join(", ")));
  return frag;
}
/* ---------- items ---------- */
var root=document.getElementById("items");
D.items.forEach(function(item){
  var card=el("section",{"class":"item"});
  card.appendChild(el("h2",null,item.label));
  card.appendChild(el("div",{"class":"meta"},item.id+(item.moment?" · "+item.moment:"")));
  var row=el("div",{"class":"row"}),labels=[];
  var cols=[];if(item.current)cols.push({m:item.current,name:U.current,cur:true});
  item.variants.forEach(function(v){cols.push({m:v,name:cap(U.take)+" "+v.key})});
  cols.forEach(function(c){
    var col=el("div",{"class":"col"+(c.cur?" cur":"")});var h=el("h3");h.appendChild(el("span",null,c.name));h.appendChild(el("span",{"class":"note"},c.m.note||""));col.appendChild(h);
    if(item.kind==="image")col.appendChild(imageCol(item,c.m));
    else if(item.kind==="audio")col.appendChild(audioCol(item,c.m,labels));
    else {var v=el("video",{controls:"",loop:"",muted:"",src:c.m.src,"class":"big"});col.appendChild(v)}
    col.appendChild(el("div",{"class":"lbl"},c.m.file));
    row.appendChild(col)});
  card.appendChild(row);
  if(item.kind==="audio")matchLevels(item,labels);
  var pick=el("div",{"class":"pick"}),st=saved[item.id]||{};
  var opts=item.variants.map(function(v){return v.key});if(item.current)opts.push("keep current");opts.push("redo");
  opts.forEach(function(o){var lab=el("label");var r=el("input",{type:"radio",name:"p_"+item.id,value:o});if(st.pick===o)r.checked=true;r.onchange=function(){saved[item.id]=saved[item.id]||{};saved[item.id].pick=o;save();render()};lab.appendChild(r);lab.appendChild(document.createTextNode(" "+(o.length===1?U.take+" "+o:o==="redo"?U.redo:U.keep_current)));pick.appendChild(lab)});
  card.appendChild(pick);
  var ta=el("textarea",{placeholder:U.note_placeholder});ta.value=st.note||"";ta.oninput=function(){saved[item.id]=saved[item.id]||{};saved[item.id].note=ta.value;save();render()};card.appendChild(ta);
  root.appendChild(card);
});
function text(){
  var lines=["round: "+D.round];
  D.items.forEach(function(it){var s=saved[it.id]||{};var p=s.pick||"(no pick)";var n=(s.note||"").replace(/\s+/g," ").trim();lines.push(it.id+" ("+it.label+"): "+p+(n?" — "+n:""))});
  return lines.join("\n");
}
function render(){document.getElementById("out").value=text()}
render();
document.getElementById("copy").onclick=function(){var t=text();var done=function(){var b=document.getElementById("copy");b.textContent=U.copied;setTimeout(function(){b.textContent=U.copy},1500)};
  if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(t).then(done,function(){fallback()})}else fallback();
  function fallback(){var o=document.getElementById("out");o.focus();o.select();try{document.execCommand("copy");done()}catch(e){alert("Select the text at the bottom and copy it.")}}};
})();
</script>
</body>
</html>
"""


def esc_html(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def main(argv=None):
    ap = argparse.ArgumentParser(description="Build a self-contained review page (images or audio) from a JSON manifest.",
                                 epilog="Manifest format: see the header of this script or references/showing-and-review.md.")
    ap.add_argument("manifest")
    ap.add_argument("-o", "--out", help="output HTML (default: next to the manifest, same name)")
    ap.add_argument("--base", help="folder that media paths are relative to (default: the manifest's folder)")
    ap.add_argument("--link", action="store_true", help="link media by relative path instead of embedding (smaller page, "
                                                         "must stay next to the media; audio levels are then not matched)")
    ap.add_argument("--open", action="store_true", help="open the page in the default browser after writing it")
    ap.add_argument("--root", default=".", help="game project root; manifest, --out and --base resolve from it")
    args = ap.parse_args(argv)
    try:
        os.chdir(args.root)
    except OSError as exc:
        die("cannot use --root %s: %s" % (args.root, exc.strerror))

    try:
        with open(args.manifest, "r", encoding="utf-8") as fh:
            manifest = json.load(fh)
    except (OSError, ValueError) as exc:
        die("cannot read manifest: %s" % exc)
    base = args.base or os.path.dirname(os.path.abspath(args.manifest))
    out = args.out or os.path.splitext(args.manifest)[0] + ".html"
    out_dir = os.path.dirname(os.path.abspath(out))
    data = build_data(manifest, base, out_dir, args.link)
    blob = json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":")).replace("</", "<\\/")
    page = PAGE.replace("__LANG__", data.get("lang", "en")).replace("__TITLE__", esc_html(data["title"])).replace("__DATA__", blob)
    os.makedirs(out_dir, exist_ok=True)
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(page)
    n = sum(len(i["variants"]) for i in data["items"])
    print("wrote %s (%d items, %d takes, %s)" % (out, len(data["items"]), n, "linked media" if args.link else "embedded media"))
    if args.open:
        webbrowser.open("file://" + os.path.abspath(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
