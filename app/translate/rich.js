/* the plugin's own Markdown display code: same formatting and chips as the panels' editors, with unsafe HTML removed */
var RICH=(function(){
  var SANI_ALLOWED = { P:1,BR:1,STRONG:1,B:1,EM:1,I:1,U:1,S:1,CODE:1,PRE:1,BLOCKQUOTE:1,
    H1:1,H2:1,H3:1,H4:1,H5:1,H6:1,UL:1,OL:1,LI:1,TABLE:1,THEAD:1,TBODY:1,TR:1,TH:1,TD:1,
    SPAN:1,A:1,HR:1,DIV:1,DEL:1,STRIKE:1 };
  var SANI_DANGER = { SCRIPT:1,STYLE:1,IFRAME:1,OBJECT:1,EMBED:1,LINK:1,META:1,BASE:1,
    IMG:1,SVG:1,MATH:1,VIDEO:1,AUDIO:1,SOURCE:1,CANVAS:1,INPUT:1,TEMPLATE:1,NOSCRIPT:1,NOEMBED:1,NOFRAMES:1,FRAME:1,FRAMESET:1 };
  var SANI_URL_PROTOCOLS = { "http:":1, "https:":1, "mailto:":1, "tel:":1 };
  var SANI_SPAN_CLASSES = { "mention":1, "node-mention":1 };
  var SANI_ATTRS = {
    SPAN: ["data-type","data-id","data-label","data-display-label","data-mention-suggestion-char","class"],
    A: ["href"], TH: ["colspan","rowspan"], TD: ["colspan","rowspan"], CODE: ["class"], PRE: ["class"],
    OL: ["start"]   // a numbered list that continues after a paragraph ("3. …") keeps its number
  };
  var SANI_HTML_NS = "http://www.w3.org/1999/xhtml";
  var SANI_MENTION_ID = /^(?:\{\{[^{}<>"']+\}\}|\(\([^()<>"']+\)\)|\|\|[^|<>"']+\|\|)$/;
  var SANI_MENTION_ID = /^(?:\{\{[^{}<>"']+\}\}|\(\([^()<>"']+\)\)|\|\|[^|<>"']+\|\|)$/;
  var MENTION_TOKEN_RE = /@(?:\{\{[^{}]+\}\}|\(\([^()]+\)\)|\|\|[^|]+\|\|)/g;
  var KNOWN_TAG = /^<(\/?)(b|i|em|strong|u|s|del|strike|code|pre|br|p|ul|ol|li|h[1-6]|blockquote|table|thead|tbody|tr|th|td|hr|a|span)((?:\s+[^\s"'>\/=]+(?:\s*=\s*(?:"[^"]*"|'[^']*'|[^\s"'=<>`]+))?)*)\s*(\/?)>/i;
  var KNOWN_COMMENT = /^<!--[\s\S]*?-->/;
  var TAG_ATTRS = { a: ["href"], td: ["colspan", "rowspan"], th: ["colspan", "rowspan"], code: ["class"], pre: ["class"], ol: ["start"],
    span: ["data-type", "data-id", "data-label", "data-display-label", "data-mention-suggestion-char", "class"] };
  var VOID_TAGS = { br: 1, hr: 1 };
  var INLINE_TAGS = { b: 1, i: 1, em: 1, strong: 1, u: 1, s: 1, del: 1, strike: 1, code: 1, a: 1, span: 1 };
  var TAG_MARK_A = "\uFDD0", TAG_MARK_B = "\uFDD1";
  var _tagStash = [];
  var BLOCK_EDGE = /<\/?(p|li|h[1-6]|td|th|blockquote|pre|ul|ol|table|tr|div|hr)\b/i;
  var _safeRenderer = null;
  var _mdInst = null;
  var MD_CHUNK = 4096, MD_LINK_MAX = 2048;
  var DAMAGED_TOKEN_RE = /@((?:\{\{){2,})(\(\([^()\n]+\)\)|\|\|[^|\n]+\|\||[A-Za-z0-9_.\\-]+)((?:\}\}){2,})/g;
  var WS_BLOCK_PARENTS = { DIV:1, OL:1, UL:1, TABLE:1, THEAD:1, TBODY:1, TFOOT:1,
    TR:1, LI:1, BLOCKQUOTE:1, COLGROUP:1 };
  var BLOCK_TAGS = { P:1, DIV:1, UL:1, OL:1, LI:1, TABLE:1, THEAD:1, TBODY:1, TFOOT:1, TR:1, TD:1, TH:1,
    BLOCKQUOTE:1, PRE:1, HR:1, H1:1, H2:1, H3:1, H4:1, H5:1, H6:1, COLGROUP:1, COL:1 };
  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"]/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c];
    });
  }
  function fenceTracker() {
    var open = null;
    return function (L) {
      var m;
      if (open) {
        m = L.match(/^ {0,3}(`{3,}|~{3,})[ \t]*$/);
        if (m && m[1].charAt(0) === open.ch && m[1].length >= open.len) open = null;
        return true;
      }
      m = L.match(/^ {0,3}(`{3,}|~{3,})(.*)$/);
      if (m && !(m[1].charAt(0) === "`" && m[2].indexOf("`") !== -1)) { open = { ch: m[1].charAt(0), len: m[1].length }; return true; }
      return false;
    };
  }
  function safeUrl(v) {
    var clean = String(v == null ? "" : v).replace(/[\u0000-\u001f\u007f-\u009f\u200b-\u200f\u2028\u2029\ufeff]/g, "").trim();
    if (!clean) return null;
    var proto;
    try { proto = new URL(clean).protocol; } catch (e) { return null; }
    return SANI_URL_PROTOCOLS[String(proto).toLowerCase()] ? clean : null;
  }
  function parseBody(html) {
    return new DOMParser().parseFromString("<!doctype html><body>" + String(html == null ? "" : html), "text/html").body;
  }
  function saniMention(sp) {
    var id = sp.getAttribute("data-id");
    if (id != null && !SANI_MENTION_ID.test(id)) {
      ["data-type", "data-id", "data-label", "data-display-label", "data-mention-suggestion-char", "class"].forEach(function (n) { sp.removeAttribute(n); });
      return;
    }
    ["data-label", "data-display-label"].forEach(function (n) {
      if (!sp.hasAttribute(n)) return;
      if (id == null) sp.removeAttribute(n); else sp.setAttribute(n, id);
    });
  }
  function sanitizeHtml(html) {
    var root;
    try { root = parseBody(html); }
    catch (e) { return htmlToText(html); }
    if (!root) return htmlToText(html);
    (function clean(node) {
      var kids = Array.prototype.slice.call(node.childNodes);
      kids.forEach(function (ch) {
        if (ch.nodeType === 8) { ch.parentNode.removeChild(ch); return; }
        if (ch.nodeType !== 1) return;
        var tag = String(ch.localName || ch.tagName || "").toUpperCase();
        if (SANI_DANGER[tag] || (ch.namespaceURI && ch.namespaceURI !== SANI_HTML_NS)) { ch.parentNode.removeChild(ch); return; }
        clean(ch);
        if (!SANI_ALLOWED[tag]) {
          while (ch.firstChild) ch.parentNode.insertBefore(ch.firstChild, ch);
          ch.parentNode.removeChild(ch);
          return;
        }
        var allow = SANI_ATTRS[tag] || [];
        Array.prototype.slice.call(ch.attributes).forEach(function (a) {
          var nm = a.name.toLowerCase();
          if (nm.indexOf("on") === 0 || allow.indexOf(nm) === -1) { ch.removeAttribute(a.name); return; }
          if (nm === "class" && (tag === "CODE" || tag === "PRE") && !/^language-[\w+#.-]+$/.test(a.value || "")) { ch.removeAttribute(a.name); return; }
          if (nm === "start" && !/^\d{1,9}$/.test(String(a.value || "").trim())) { ch.removeAttribute(a.name); return; }
          if (nm === "class" && tag === "SPAN") {
            var cls = String(a.value || "").split(/\s+/).filter(function (c) { return SANI_SPAN_CLASSES[c]; });
            if (cls.length) ch.setAttribute("class", cls.join(" ")); else ch.removeAttribute(a.name);
            return;
          }
          if (nm === "href") {
            var u = safeUrl(a.value);
            if (u == null) ch.removeAttribute(a.name); else if (u !== a.value) ch.setAttribute("href", u);
          }
        });
        if (tag === "SPAN") saniMention(ch);
      });
    })(root);
    return root.innerHTML;
  }
  function isVariableToken(tok) { return /^@+\{\{/.test(tok); }
  function hydrateMentions(html, opts) {
    var varsOnly = !!(opts && opts.varsOnly);
    var doc, root;
    try { root = parseBody(html); doc = root.ownerDocument; }
    catch (e) { return String(html || ""); }
    if (!root) return String(html || "");
    var walker = doc.createTreeWalker(root, NodeFilter.SHOW_TEXT, null);
    var nodes = [], n;
    while ((n = walker.nextNode())) nodes.push(n);
    nodes.forEach(function (tn) {
      var text = tn.nodeValue;
      if (!text || text.indexOf("@") === -1) return;
      MENTION_TOKEN_RE.lastIndex = 0;
      if (!MENTION_TOKEN_RE.test(text)) return;
      var p = tn.parentNode;
      if (p && p.closest && p.closest('[data-type="mention"], .mention, .node-mention')) return;
      if (p && p.closest && p.closest("code, pre")) return;
      MENTION_TOKEN_RE.lastIndex = 0;
      var frag = doc.createDocumentFragment(), last = 0, m;
      while ((m = MENTION_TOKEN_RE.exec(text))) {
        var tok = m[0];
        if (varsOnly && !isVariableToken(tok)) continue;
        if (m.index > last) frag.appendChild(doc.createTextNode(text.slice(last, m.index)));
        var id = tok.replace(/^@+/, "");
        var span = doc.createElement("span");
        span.setAttribute("data-type", "mention");
        span.setAttribute("data-id", id);
        span.textContent = tok;
        frag.appendChild(span);
        last = m.index + tok.length;
      }
      if (last < text.length) frag.appendChild(doc.createTextNode(text.slice(last)));
      tn.parentNode.replaceChild(frag, tn);
    });
    return root.innerHTML;
  }
  function formattingTag(raw) {
    var m = raw.match(KNOWN_TAG);
    if (!m || m[0].length !== raw.length) return null;
    var name = m[2].toLowerCase(), close = !!m[1], attrs = m[3] || "";
    if (close && (attrs.trim() || m[4])) return null;
    var allow = TAG_ATTRS[name] || [], seen = {}, ok = true, ar = /([^\s"'>\/=]+)(?:\s*=\s*("[^"]*"|'[^']*'|[^\s"'=<>`]+))?/g, am;
    while ((am = ar.exec(attrs))) {
      var an = am[1].toLowerCase(), av = (am[2] || "").replace(/^["']|["']$/g, "");
      if (allow.indexOf(an) === -1 || seen[an]) { ok = false; break; }
      seen[an] = av;
    }
    if (!ok) return null;
    if (name === "span" && !close && seen["data-type"] !== "mention") return null;
    return { name: name, close: close };
  }
  function stashTag(raw) {
    var t = formattingTag(raw);
    if (!t) return esc(raw);
    _tagStash.push({ raw: raw, name: t.name, close: t.close });
    return TAG_MARK_A + (_tagStash.length - 1) + TAG_MARK_B;
  }
  function resolveTagMarks(html) {
    var re = new RegExp(TAG_MARK_A + "(\\d+)" + TAG_MARK_B, "g"), m, toks = [];
    while ((m = re.exec(html))) toks.push({ i: +m[1], at: m.index, end: m.index + m[0].length });
    if (!toks.length) return html;
    var keep = {}, stack = [];
    toks.forEach(function (tk) {
      var t = _tagStash[tk.i]; if (!t) return;
      if (VOID_TAGS[t.name]) { keep[tk.i] = true; return; }
      if (!t.close) { stack.push(tk); return; }
      for (var j = stack.length - 1; j >= 0; j--) {
        var o = stack[j], ot = _tagStash[o.i];
        if (ot.name !== t.name) continue;
        if (INLINE_TAGS[t.name] && BLOCK_EDGE.test(html.slice(o.end, tk.at).replace(re, ""))) break;
        keep[o.i] = keep[tk.i] = true;
        stack.splice(j, 1);
        break;
      }
    });
    return html.replace(re, function (all, i) {
      var t = _tagStash[+i];
      return !t ? "" : keep[+i] ? t.raw : esc(t.raw);
    });
  }
  function htmlSafeRenderer() {
    if (_safeRenderer || !window.marked || !window.marked.Renderer) return _safeRenderer;
    var r = new window.marked.Renderer();
    r.html = function (html, block) {
      var src = typeof html === "object" && html ? (html.text || html.raw || "") : String(html || "");
      if (typeof html === "object" && html) block = !!html.block;
      if (block) {
        var noComments = src.replace(/<!--[\s\S]*?(-->|$)/g, "");
        var anyTag = false, tr = /<\/?[A-Za-z][^>]*>/g, tm;
        while ((tm = tr.exec(noComments))) { if (formattingTag(tm[0])) { anyTag = true; break; } }
        if (!anyTag) {
          if (!noComments.trim()) return "";
          return renderMarkdownRaw(noComments.replace(/</g, "\\<"));
        }
      }
      var out = "", rest = src;
      while (rest.length) {
        var lt = rest.indexOf("<");
        if (lt === -1) { out += esc(rest); break; }
        out += esc(rest.slice(0, lt));
        rest = rest.slice(lt);
        var c = rest.match(KNOWN_COMMENT);
        if (c) { out += c[0]; rest = rest.slice(c[0].length); continue; }
        var m = rest.match(/^<\/?[A-Za-z][A-Za-z0-9-]*(?:\s+[^\s"'>\/=]+(?:\s*=\s*(?:"[^"]*"|'[^']*'|[^\s"'=<>`]+))?)*\s*\/?>/);
        if (m) { out += stashTag(m[0]); rest = rest.slice(m[0].length); }
        else { out += "&lt;"; rest = rest.slice(1); }
      }
      return out;
    };
    _safeRenderer = r;
    return r;
  }
  function markedInstance() {
    if (_mdInst) return _mdInst;
    if (!window.marked) return null;
    if (typeof window.marked.Marked !== "function") return null;
    var inst = new window.marked.Marked({ gfm: true, breaks: true, renderer: htmlSafeRenderer() });
    var protoTok = window.marked.Tokenizer && window.marked.Tokenizer.prototype;
    inst.use({ tokenizer: {
      paragraph: function (src) {
        var cap = this.rules.block.paragraph.exec(src);
        if (!cap) return undefined;
        var text = cap[1].charAt(cap[1].length - 1) === "\n" ? cap[1].slice(0, -1) : cap[1];
        return { type: "paragraph", raw: cap[0], text: text, tokens: mdInlineChunks(this.lexer, text) };
      },
      text: function (src) {
        var cap = this.rules.block.text.exec(src);
        if (!cap) return undefined;
        return { type: "text", raw: cap[0], text: cap[0], tokens: mdInlineChunks(this.lexer, cap[0]) };
      },
      link: function (src) {
        if (src.length <= MD_LINK_MAX || !protoTok || !protoTok.link) return false;
        return protoTok.link.call(this, src.slice(0, MD_LINK_MAX)) || undefined;
      },
      del: function (src) {
        var m = /^~~(?!\s)([\s\S]*?\S)~~(?!~)/.exec(src);
        if (!m) return undefined;
        return { type: "del", raw: m[0], text: m[1], tokens: this.lexer.inlineTokens(m[1]) };
      },
      inlineText: function (src) {
        var t = this.rules.inline.text.exec(src);
        if (!t) return undefined;
        var raw = t[0];
        return { type: "text", raw: raw, text: this.lexer.state.inRawBlock ? raw : raw.replace(/[&<>"']/g, function (c) {
          return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
        }) };
      }
    } });
    _mdInst = inst;
    return inst;
  }
  function mdInlineChunks(lexer, text) {
    if (text.length <= MD_CHUNK * 2) return lexer.inline(text);
    var tokens = [], lines = text.split("\n"), buf = "", ticks = 0, first = true;
    for (var i = 0; i < lines.length; i++) {
      var ln = lines[i];
      buf += (i ? "\n" : "") + ln;
      ticks += (ln.match(/`/g) || []).length;
      if (i < lines.length - 1 && buf.length >= MD_CHUNK && ticks % 2 === 0 && !/(\\| {2,})$/.test(ln) && lines[i + 1].trim()) {
        lexer.inline(buf, tokens);
        buf = ""; first = false;
      }
    }
    if (buf || first) lexer.inline(buf, tokens);
    return tokens;
  }
  function escapeParenLists(md) {
    var inFence = fenceTracker();
    return String(md == null ? "" : md).split("\n").map(function (line) {
      if (inFence(line)) return line;
      return line.replace(/^(\s*(?:(?:[-*+]|\d{1,9}\.)[ \t]+|>[ \t]?)*)(\d{1,9})\)(?=[ \t]|$)/, "$1$2\\)");
    }).join("\n");
  }
  function renderMarkdownRaw(md) {
    var inst = markedInstance();
    if (inst) return inst.parse(String(md == null ? "" : md));
    if (window.marked && window.marked.parse) return window.marked.parse(String(md == null ? "" : md), { gfm: true, breaks: true, renderer: htmlSafeRenderer() });
    return null;
  }
  function renderMarkdown(md) {
    md = escapeParenLists(String(md == null ? "" : md).replace(/[\uFDD0\uFDD1\u0000-\u0008\u000B\u000C\u000E-\u001F\u007F-\u009F]/g, ""));
    var html = null;
    _tagStash = [];
    try { html = renderMarkdownRaw(md); } catch (e) { html = null; }
    if (html == null) {
      html = "<p>" + esc(md).replace(/\n{2,}/g, "</p><p>").replace(/\n/g, "<br>") + "</p>";
    }
    html = resolveTagMarks(String(html));
    _tagStash = [];
    return html;
  }
  function protectPipeTokens(md) {
    var inFence = fenceTracker();
    return String(md || "").split("\n").map(function (line) {
      if (inFence(line) || !/^\s*\|/.test(line)) return line;
      return line.replace(/@\|\|([^|\n]+?)\|\|/g, "@\\|\\|$1\\|\\|");
    }).join("\n");
  }
  function healDamagedTokens(md) {
    return String(md == null ? "" : md).replace(DAMAGED_TOKEN_RE, function (all, open, inner, close) {
      if (open.length !== close.length) return all;
      inner = inner.replace(/([A-Za-z0-9])\\_(?=[A-Za-z0-9])/g, "$1_");
      return /^(\(\(|\|\|)/.test(inner) ? "@" + inner : "@{{" + inner + "}}";
    });
  }
  function isBlockNode(n) { return n.nodeType === 1 && !!BLOCK_TAGS[n.tagName]; }
  function collapseStructuralWhitespace(html) {
    var root;
    try { root = parseBody(html); }
    catch (e) { return String(html || ""); }
    if (!root) return String(html || "");
    (function walk(node) {
      Array.prototype.slice.call(node.childNodes).forEach(function (ch) {
        if (ch.nodeType === 1) walk(ch);
      });
      if (node === root || WS_BLOCK_PARENTS[node.tagName]) {
        Array.prototype.slice.call(node.childNodes).forEach(function (ch) {
          if (ch.nodeType !== 3 || /\S/.test(ch.nodeValue)) return;
          var prev = ch.previousSibling, next = ch.nextSibling;
          if (!prev || !next || isBlockNode(prev) || isBlockNode(next)) node.removeChild(ch);
        });
      }
    })(root);
    return root.innerHTML;
  }
  function htmlToText(html) {
    return String(html || "")
      .replace(/<\/(p|div|h[1-6]|li|tr)>/gi, "\n")
      .replace(/<br\s*\/?>/gi, "\n")
      .replace(/<[^>]+>/g, "")
      .replace(/&nbsp;/g, " ").replace(/&amp;/g, "&")
      .replace(/&lt;/g, "<").replace(/&gt;/g, ">")
      .trim();
  }
 return function(md){md=protectPipeTokens(healDamagedTokens(md));var h=String(renderMarkdown(md)).replace(/\n<\/code><\/pre>/g,"</code></pre>");return collapseStructuralWhitespace(sanitizeHtml(hydrateMentions(h)))}})();
