"""A small Markdown renderer - just what the course files use, no dependencies.

Block level: headings, paragraphs, fenced code, tables, lists (nested by indent), block quotes,
horizontal rules. Inline: `code`, **bold**, *italic*, [links](target), <autolinks>.
Every bit of text is HTML-escaped; raw HTML in the Markdown is shown as text, not run.

`link` is a function (target -> (href or None, title)) so the caller decides where links go.
"""
import html
import re

_FENCE = re.compile(r"^(\s*)(```|~~~)\s*([\w+-]*)\s*$")
_HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
_HR = re.compile(r"^\s{0,3}([-*_])(\s*\1){2,}\s*$")
_LIST = re.compile(r"^(\s*)([-*+]|\d+[.)])\s+(.*)$")
_TABLE_SEP = re.compile(r"^\s*\|?\s*:?-+:?\s*(\|\s*:?-+:?\s*)*\|?\s*$")


def slug(text):
    s = re.sub(r"<[^>]+>", "", text).lower()
    s = re.sub(r"[^\w\s-]", "", s)
    return re.sub(r"[\s]+", "-", s).strip("-")


def _no_link(target):
    return target, ""


def inline(text, link=_no_link):
    out, i, n = [], 0, len(text)
    while i < n:
        c = text[i]
        if c == "\\" and i + 1 < n and text[i + 1] in "\\`*_[]()#+-.!|<>":
            out.append(html.escape(text[i + 1]))
            i += 2
            continue
        if c == "`":
            m = re.match(r"(`+)(.+?)\1(?!`)", text[i:], re.S)
            if m:
                out.append("<code>%s</code>" % html.escape(m.group(2).strip()))
                i += m.end()
                continue
        if c == "[":
            m = re.match(r"\[((?:[^\[\]]|\[[^\]]*\])*)\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)", text[i:])
            if m:
                href, title = link(m.group(2))
                label = inline(m.group(1), link)
                if href:
                    out.append('<a href="%s"%s>%s</a>' % (
                        html.escape(href), ' title="%s"' % html.escape(title) if title else "", label))
                else:
                    out.append('<span class="filelink" title="%s">%s</span>' % (html.escape(title), label))
                i += m.end()
                continue
        if c == "<":
            m = re.match(r"<(https?://[^>\s]+)>", text[i:])
            if m:
                u = html.escape(m.group(1))
                out.append('<a href="%s">%s</a>' % (u, u))
                i += m.end()
                continue
        if text.startswith("**", i) or text.startswith("__", i):
            d = text[i:i + 2]
            j = text.find(d, i + 2)
            if j > i + 2 and not text[i + 2].isspace():
                out.append("<strong>%s</strong>" % inline(text[i + 2:j], link))
                i = j + 2
                continue
        if c in "*_":
            prev = text[i - 1] if i else " "
            if not (c == "_" and prev.isalnum()) and i + 1 < n and not text[i + 1].isspace():
                j = i + 1
                while True:
                    j = text.find(c, j)
                    if j < 0 or text[j - 1].isspace():
                        j = -1
                        break
                    if c == "_" and j + 1 < n and text[j + 1].isalnum():
                        j += 1
                        continue
                    if text.startswith(c * 2, j):
                        j += 2
                        continue
                    break
                if j > i + 1:
                    out.append("<em>%s</em>" % inline(text[i + 1:j], link))
                    i = j + 1
                    continue
        out.append(html.escape(c))
        i += 1
    s = "".join(out)
    # bare URLs
    return re.sub(r'(?<![="\'>])(https?://[^\s<)]+[^\s<).,;:])',
                  lambda m: '<a href="%s">%s</a>' % (m.group(1), m.group(1)), s)


def _cells(row):
    row = row.strip()
    if row.startswith("|"):
        row = row[1:]
    if row.endswith("|") and not row.endswith("\\|"):
        row = row[:-1]
    cells, cur, tick = [], "", False
    i = 0
    while i < len(row):
        ch = row[i]
        if ch == "\\" and i + 1 < len(row) and row[i + 1] == "|":
            cur += "|"
            i += 2
            continue
        if ch == "`":
            tick = not tick
        if ch == "|" and not tick:
            cells.append(cur.strip())
            cur = ""
        else:
            cur += ch
        i += 1
    cells.append(cur.strip())
    return cells


def render(text, link=_no_link):
    """Markdown -> (html, [(level, text, id), ...] headings)."""
    lines = text.replace("\t", "    ").split("\n")
    toc, used = [], {}

    def heading_id(t):
        base = slug(t) or "section"
        k = used.get(base, 0)
        used[base] = k + 1
        return base if k == 0 else "%s-%d" % (base, k)

    def blocks(lines):
        out, i, n = [], 0, len(lines)
        para = []

        def flush():
            if para:
                out.append("<p>%s</p>" % inline(" ".join(l.strip() for l in para), link))
                para.clear()

        while i < n:
            line = lines[i]
            if not line.strip():
                flush()
                i += 1
                continue
            m = _FENCE.match(line)
            if m:
                flush()
                ind, fence, lang = len(m.group(1)), m.group(2), m.group(3)
                body = []
                i += 1
                while i < n and not lines[i].strip().startswith(fence):
                    l = lines[i]
                    body.append(l[ind:] if l[:ind].strip() == "" else l)
                    i += 1
                i += 1
                cls = ' class="lang-%s"' % html.escape(lang) if lang else ""
                out.append('<pre%s><code>%s</code></pre>' % (cls, html.escape("\n".join(body))))
                continue
            m = _HEADING.match(line)
            if m:
                flush()
                lvl, t = len(m.group(1)), m.group(2)
                hid = heading_id(t)
                inner = inline(t, link)
                toc.append((lvl, re.sub(r"<[^>]+>", "", inner), hid))
                out.append('<h%d id="%s">%s</h%d>' % (lvl, hid, inner, lvl))
                i += 1
                continue
            if _HR.match(line) and not para:
                out.append("<hr>")
                i += 1
                continue
            if "|" in line and i + 1 < n and _TABLE_SEP.match(lines[i + 1]) and "-" in lines[i + 1]:
                flush()
                head = _cells(line)
                aligns = []
                for c in _cells(lines[i + 1]):
                    c = c.strip()
                    aligns.append("center" if c.startswith(":") and c.endswith(":") else
                                  "right" if c.endswith(":") else "left" if c.startswith(":") else "")
                i += 2
                rows = []
                while i < n and lines[i].strip() and "|" in lines[i]:
                    rows.append(_cells(lines[i]))
                    i += 1

                def td(tag, c, k):
                    a = aligns[k] if k < len(aligns) and aligns[k] else ""
                    return "<%s%s>%s</%s>" % (tag, ' style="text-align:%s"' % a if a else "", inline(c, link), tag)
                h = "".join(td("th", c, k) for k, c in enumerate(head))
                b = "".join("<tr>%s</tr>" % "".join(td("td", c, k) for k, c in enumerate(r)) for r in rows)
                out.append('<div class="tablewrap"><table><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>' % (h, b))
                continue
            if line.lstrip().startswith(">"):
                flush()
                quote = []
                while i < n and lines[i].lstrip().startswith(">"):
                    quote.append(re.sub(r"^\s*>\s?", "", lines[i]))
                    i += 1
                out.append("<blockquote>%s</blockquote>" % blocks(quote))
                continue
            m = _LIST.match(line)
            if m and (not para or len(m.group(1)) < 4):
                flush()
                base = len(m.group(1))
                ordered = m.group(2)[0].isdigit()
                items = []
                while i < n:
                    m = _LIST.match(lines[i])
                    if m and len(m.group(1)) == base and m.group(2)[0].isdigit() == ordered:
                        content_ind = len(m.group(1)) + len(m.group(2)) + 1
                        item = [m.group(3)]
                        i += 1
                        while i < n:
                            l = lines[i]
                            if not l.strip():
                                # a blank line continues the item only if the next line is indented
                                if i + 1 < n and lines[i + 1].strip() and \
                                        len(lines[i + 1]) - len(lines[i + 1].lstrip()) > base:
                                    item.append("")
                                    i += 1
                                    continue
                                break
                            ind = len(l) - len(l.lstrip())
                            lm = _LIST.match(l)
                            if lm and ind <= base:
                                break
                            if ind <= base and (_HEADING.match(l) or _FENCE.match(l) or l.lstrip().startswith(">")):
                                break
                            item.append(l[min(ind, content_ind):] if ind > base else l.strip())
                            i += 1
                        items.append(item)
                    else:
                        break
                tag = "ol" if ordered else "ul"
                lis = []
                for item in items:
                    inner = blocks(item)
                    # tight lists: unwrap a single paragraph
                    if "" not in item:
                        inner = re.sub(r"^<p>(.*?)</p>", r"\1", inner, count=1, flags=re.S)
                    lis.append("<li>%s</li>" % inner)
                out.append("<%s>%s</%s>" % (tag, "".join(lis), tag))
                continue
            para.append(line)
            i += 1
        flush()
        return "\n".join(out)

    return blocks(lines), toc
