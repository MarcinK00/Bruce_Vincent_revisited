"""Convert All_4.md into a publication-grade PDF (All_4.pdf) via headless Chrome + KaTeX."""
import base64
import html
import os
import re
import subprocess
from pathlib import Path


def md_to_html_body(md_text):
    lines = md_text.splitlines()
    out = []
    i = 0
    n = len(lines)

    # First block: title + author metadata
    title = ""
    if i < n and lines[i].startswith("# "):
        title = lines[i][2:].strip()
        i += 1
    while i < n and lines[i].strip() == "":
        i += 1

    author_lines = []
    while i < n and not lines[i].startswith("## "):
        if lines[i].strip():
            author_lines.append(lines[i].strip())
        i += 1

    out.append('<header class="paper-header">')
    out.append(f'<h1 class="paper-title">{html.escape(title)}</h1>')
    if author_lines:
        out.append('<div class="author-block">')
        for al in author_lines:
            al_html = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', al)
            al_html = re.sub(r'\[(.+?)\]\((.+?)\)', r'<a href="\2">\1</a>', al_html)
            out.append(f'<div>{al_html}</div>')
        out.append('</div>')
    out.append('</header>')

    def inline_fmt(s):
        # Protect math spans first
        math_spans = []

        def save_math(m):
            math_spans.append(m.group(0))
            return f"@@MATH{len(math_spans)-1}@@"

        s = re.sub(r'\$(?!\$)([^\$]+?)\$', save_math, s)
        s = html.escape(s)
        s = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', s)
        s = re.sub(r'\*(.+?)\*', r'<em>\1</em>', s)
        s = re.sub(r'https://doi\.org/(\S+)', r'<a href="https://doi.org/\1">https://doi.org/\1</a>', s)
        for idx, mstr in enumerate(math_spans):
            s = s.replace(f"@@MATH{idx}@@", mstr)
        return s

    while i < n:
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        # Display math block $$...$$
        if stripped.startswith("$$"):
            math_buf = [stripped]
            while not stripped.endswith("$$") or (len(math_buf) == 1 and stripped == "$$"):
                i += 1
                if i >= n:
                    break
                stripped = lines[i].strip()
                math_buf.append(stripped)
            expr = "\n".join(math_buf)
            # Extract \tag{...} for clean right-aligned numbering
            m_tag = re.search(r'\\tag\{(\d+)\}', expr)
            tag_num = m_tag.group(1) if m_tag else None
            expr_clean = re.sub(r'\\tag\{\d+\}', '', expr).strip()
            if expr_clean.startswith("$$") and expr_clean.endswith("$$"):
                expr_clean = expr_clean[2:-2].strip()
            if tag_num:
                out.append(
                    f'<div class="eq-row"><div class="eq-math">$${expr_clean}$$</div>'
                    f'<div class="eq-num">({tag_num})</div></div>'
                )
            else:
                out.append(f'<div class="eq-row"><div class="eq-math">$${expr_clean}$$</div></div>')
            i += 1
            continue

        # Headings
        if stripped.startswith("## "):
            out.append(f'<h2>{inline_fmt(stripped[3:].strip())}</h2>')
            i += 1
            continue
        if stripped.startswith("### "):
            out.append(f'<h3>{inline_fmt(stripped[4:].strip())}</h3>')
            i += 1
            continue

        # Figure + caption
        m_img = re.match(r'!\[(.*?)\]\((.*?)\)', stripped)
        if m_img:
            alt, path = m_img.group(1), m_img.group(2)
            # Prefer SVG if available
            svg_path = Path(path).with_suffix('.svg')
            img_path = svg_path if svg_path.exists() else Path(path)
            mime = 'image/svg+xml' if img_path.suffix == '.svg' else 'image/png'
            b64 = base64.b64encode(img_path.read_bytes()).decode('ascii')
            # Look ahead for italic caption
            j = i + 1
            while j < n and not lines[j].strip():
                j += 1
            cap_html = ""
            if j < n and lines[j].strip().startswith("*") and lines[j].strip().endswith("*"):
                cap_html = inline_fmt(lines[j].strip()[1:-1])
                i = j + 1
            else:
                i += 1
            # Adjust width nicely per figure
            fig_class = "fig-narrow" if "Figure3" in path else "fig-wide"
            out.append(
                f'<figure class="{fig_class}">'
                f'<img src="data:{mime};base64,{b64}" alt="{html.escape(alt)}" />'
                f'<figcaption>{cap_html}</figcaption>'
                f'</figure>'
            )
            continue

        # Table caption (**Table 1.** ...)
        if stripped.startswith("**Table "):
            cap_text = inline_fmt(stripped)
            out.append(f'<div class="table-caption">{cap_text}</div>')
            i += 1
            continue

        # Markdown table
        if stripped.startswith("|") and i + 1 < n and re.match(r'^\|[\s\-:|]+\|$', lines[i + 1].strip()):
            headers = [c.strip() for c in stripped.strip("|").split("|")]
            aligns = []
            for seg in lines[i + 1].strip().strip("|").split("|"):
                seg = seg.strip()
                if seg.endswith(":") and seg.startswith(":"):
                    aligns.append("center")
                elif seg.endswith(":"):
                    aligns.append("right")
                else:
                    aligns.append("left")
            out.append('<table class="paper-table"><thead><tr>')
            for h, al in zip(headers, aligns):
                out.append(f'<th style="text-align:{al}">{inline_fmt(h)}</th>')
            out.append('</tr></thead><tbody>')
            i += 2
            while i < n and lines[i].strip().startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                out.append('<tr>')
                for c, al in zip(cells, aligns):
                    out.append(f'<td style="text-align:{al}">{inline_fmt(c)}</td>')
                out.append('</tr>')
                i += 1
            out.append('</tbody></table>')
            continue

        # Ordered list (References)
        if re.match(r'^\d+\.\s+', stripped):
            out.append('<ol class="ref-list">')
            while i < n and re.match(r'^\d+\.\s+', lines[i].strip()):
                item = re.sub(r'^\d+\.\s+', '', lines[i].strip())
                out.append(f'<li>{inline_fmt(item)}</li>')
                i += 1
            out.append('</ol>')
            continue

        # Normal paragraph (join contiguous lines)
        para = [stripped]
        i += 1
        while i < n and lines[i].strip() and not lines[i].strip().startswith(("#", "$$", "![", "|", "**Table ")) and not re.match(r'^\d+\.\s+', lines[i].strip()):
            para.append(lines[i].strip())
            i += 1
        out.append(f'<p>{inline_fmt(" ".join(para))}</p>')

    return "\n".join(out)


def build_html(body_html):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<title>Estimating electrolyte diffusion resistance from a single Li|Li cell</title>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.css">
<script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.js"></script>
<script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/contrib/auto-render.min.js"
  onload="renderMathInElement(document.body, {{delimiters:[{{left:'$$',right:'$$',display:true}},{{left:'$',right:'$',display:false}}],throwOnError:false}}); window.__katexDone=true;"></script>
<style>
  @page {{
    size: A4;
    margin: 20mm 18mm 20mm 18mm;
    @bottom-center {{
      content: counter(page);
      font-family: "Segoe UI", Arial, sans-serif;
      font-size: 9pt;
      color: #556;
    }}
  }}
  body {{
    font-family: "Georgia", "Times New Roman", serif;
    font-size: 9.8pt;
    line-height: 1.46;
    color: #18232c;
    margin: 0;
    padding: 0;
  }}
  .paper-header {{
    text-align: center;
    border-bottom: 1.4px solid #163246;
    padding-bottom: 10pt;
    margin-bottom: 14pt;
  }}
  .paper-title {{
    font-family: "Segoe UI", "Helvetica Neue", Arial, sans-serif;
    font-size: 16pt;
    font-weight: 700;
    line-height: 1.25;
    color: #163246;
    margin: 0 0 8pt 0;
  }}
  .author-block {{
    font-family: "Segoe UI", Arial, sans-serif;
    font-size: 9.3pt;
    line-height: 1.4;
    color: #2f4352;
  }}
  .author-block a {{
    color: #037e78;
    text-decoration: none;
  }}
  h2 {{
    font-family: "Segoe UI", "Helvetica Neue", Arial, sans-serif;
    font-size: 11.4pt;
    font-weight: 700;
    color: #163246;
    margin: 13pt 0 5pt 0;
    border-bottom: 0.6px solid #cfd8de;
    padding-bottom: 2pt;
    break-after: avoid;
  }}
  h3 {{
    font-family: "Segoe UI", "Helvetica Neue", Arial, sans-serif;
    font-size: 10pt;
    font-weight: 700;
    color: #203c50;
    margin: 9pt 0 3pt 0;
    break-after: avoid;
  }}
  p {{
    margin: 0 0 6.5pt 0;
    text-align: justify;
    hyphens: auto;
  }}
  .eq-row {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin: 7pt 0;
    break-inside: avoid;
  }}
  .eq-math {{
    flex: 1;
    text-align: center;
  }}
  .eq-num {{
    width: 28pt;
    text-align: right;
    font-size: 9.5pt;
    color: #163246;
  }}
  .katex-display {{
    margin: 0 !important;
  }}
  figure {{
    margin: 10pt auto 11pt auto;
    text-align: center;
    break-inside: avoid;
  }}
  figure.fig-wide img {{
    width: 100%;
    height: auto;
  }}
  figure.fig-narrow img {{
    width: 72%;
    height: auto;
  }}
  figcaption {{
    font-family: "Segoe UI", Arial, sans-serif;
    font-size: 8.3pt;
    line-height: 1.35;
    color: #364957;
    text-align: left;
    margin-top: 4pt;
    padding: 0 4pt;
  }}
  .table-caption {{
    font-family: "Segoe UI", Arial, sans-serif;
    font-size: 8.8pt;
    color: #163246;
    margin: 9pt 0 3pt 0;
    break-after: avoid;
  }}
  table.paper-table {{
    width: 82%;
    margin: 0 auto 10pt auto;
    border-collapse: collapse;
    font-family: "Segoe UI", Arial, sans-serif;
    font-size: 9pt;
    break-inside: avoid;
  }}
  table.paper-table th {{
    border-top: 1.2px solid #163246;
    border-bottom: 0.9px solid #163246;
    padding: 4pt 8pt;
    color: #163246;
    font-weight: 700;
  }}
  table.paper-table td {{
    padding: 3.5pt 8pt;
    border-bottom: 0.4px solid #dce4e9;
  }}
  table.paper-table tbody tr:last-child td {{
    border-bottom: 1.2px solid #163246;
  }}
  ol.ref-list {{
    font-size: 8.5pt;
    line-height: 1.38;
    padding-left: 16pt;
    margin: 4pt 0 0 0;
  }}
  ol.ref-list li {{
    margin-bottom: 2.5pt;
  }}
  ol.ref-list a {{
    color: #037e78;
    text-decoration: none;
  }}
</style>
</head>
<body>
{body_html}
</body>
</html>"""


def main():
    md_text = Path("All_4.md").read_text(encoding="utf-8")
    body = md_to_html_body(md_text)
    full_html = build_html(body)
    html_path = Path("All_4.html").resolve()
    pdf_path = Path("All_4.pdf").resolve()
    html_path.write_text(full_html, encoding="utf-8")
    print(f"Wrote {html_path.name}")

    chrome = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    if not os.path.exists(chrome):
        chrome = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

    cmd = [
        chrome,
        "--headless=new",
        "--disable-gpu",
        "--no-pdf-header-footer",
        "--virtual-time-budget=8000",
        f"--print-to-pdf={pdf_path}",
        html_path.as_uri(),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        print("STDERR:", res.stderr)
        raise SystemExit(res.returncode)
    print(f"Saved {pdf_path.name} ({pdf_path.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
