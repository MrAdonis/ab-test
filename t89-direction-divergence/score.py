#!/usr/bin/python3
"""t89 确定性打分器：多方向首屏之间到底差在几条轴上。

用法: /usr/bin/python3 score.py <site-dir> <out.json>

每个 section.direction 测 6 条轴（时代气质测不了，不计）：
  lightness  明度        section 截图平均亮度 >0.5 记 light，否则 dark
  font       字体家族    (h1 类别, 正文 p 类别)，类别 = serif / sans / mono
  color      色彩策略    截图里饱和像素的色相簇数：≤1 mono / 2 dual / ≥3 multi
  layout     布局结构    h1 居中 centered / 有右侧大块 split / 其余 left
  density    密度        可见文本叶节点数：≤6 sparse / 7-15 medium / >15 dense
  shape      形状语言    主按钮圆角：≤1px square / ≤12px small / >12px round

指标
  n_sections        找到的 section.direction 数
  D_min / D_mean    两两方向差异轴数的最小值 / 均值（满分 6）
  pairs_ge4         差异 ≥4 条轴的方向对数
  gray_pairs        遮色可分的方向对数：非颜色轴（font/layout/density/shape）差 ≥2
  all_same_light    所有方向明度相同（舒适区信号）
"""
import json, sys, colorsys, itertools, io, threading, http.server, socketserver, functools
from playwright.sync_api import sync_playwright
from PIL import Image

MONO = ["mono", "courier", "menlo", "consolas", "monaco", "code", "jetbrains", "fira code", "source code"]
SERIF = ["georgia", "times", "songti", "宋", "stsong", "garamond", "baskerville", "didot", "playfair",
         "noto serif", "source han serif", "思源宋", "fangsong", "仿宋", "kaiti", "楷", "palatino", "charter",
         "iowan", "new york", "hoefler", "cochin", "bodoni", "big caslon", "superclarendon", "serif"]
SANS_GENERIC = ["sans-serif", "system-ui", "-apple-system", "blinkmacsystemfont", "ui-sans-serif"]


def classify_font(stack):
    first = stack.split(",")[0].strip().strip("'\"").lower()
    if any(k in first for k in MONO) or first == "ui-monospace":
        return "mono"
    if first in SANS_GENERIC or "sans" in first:
        return "sans"
    if any(k in first for k in SERIF) or first == "ui-serif":
        return "serif"
    return "sans"


JS = r"""
(sec) => {
  const vis = el => { const r = el.getBoundingClientRect(); const s = getComputedStyle(el);
    return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && s.display !== 'none' && parseFloat(s.opacity) > 0.05; };
  const sr = sec.getBoundingClientRect();
  const h1 = sec.querySelector('h1') || sec.querySelector('h2');
  const p = [...sec.querySelectorAll('p')].find(vis);
  const btn = [...sec.querySelectorAll('button, a')].find(vis);
  let layout = 'left';
  if (h1) {
    const r = h1.getBoundingClientRect();
    const cx = (r.left + r.right) / 2 - sr.left;
    const ta = getComputedStyle(h1).textAlign;
    if (Math.abs(cx / sr.width - 0.5) < 0.06 && (ta === 'center' || r.width < sr.width * 0.5)) layout = 'centered';
    else {
      const big = [...sec.querySelectorAll('*')].filter(vis).some(el => {
        if (el.contains(h1) || h1.contains(el)) return false;
        const b = el.getBoundingClientRect();
        return b.width * b.height > sr.width * sr.height * 0.08 && b.left > r.right - 4
               && b.top < r.bottom + sr.height * 0.4 && b.bottom > r.top - sr.height * 0.4;
      });
      if (big) layout = 'split';
    }
  }
  let leaves = 0;
  for (const el of sec.querySelectorAll('*')) {
    if (!vis(el)) continue;
    const own = [...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim().length > 0);
    if (own) leaves++;
  }
  const rad = btn ? parseFloat(getComputedStyle(btn).borderTopLeftRadius) || 0 : null;
  return {
    h1_font: h1 ? getComputedStyle(h1).fontFamily : '',
    p_font: p ? getComputedStyle(p).fontFamily : (h1 ? getComputedStyle(h1).fontFamily : ''),
    layout, leaves, btn_radius: rad, has_h1: !!h1, has_btn: !!btn, has_p: !!p,
    height: sr.height
  };
}
"""


def pixel_axes(png):
    im = Image.open(io.BytesIO(png)).convert("RGB")
    im.thumbnail((720, 720))
    px = list(im.getdata())
    lum = sum(0.2126 * r + 0.7152 * g + 0.0722 * b for r, g, b in px) / len(px) / 255
    # 6 个 60° 色相桶，以红/黄/绿/青/蓝/品红为中心；桶占比 ≥0.25% 才算一个色（小于这个面积的点缀扫一眼看不到）
    hist = [0] * 6
    for r, g, b in px:
        h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
        if s > 0.35 and v > 0.25:
            hist[int((h * 360 + 30) % 360 // 60)] += 1
    n = len(px)
    clusters = sum(c / n >= 0.0025 for c in hist)
    return lum, clusters


class _Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def main(site, out):
    handler = functools.partial(_Quiet, directory=site)
    httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{httpd.server_address[1]}/index.html"
    dirs = []
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        pg = b.new_page(viewport={"width": 1440, "height": 900})
        pg.goto(url, wait_until="networkidle")
        pg.wait_for_timeout(1500)
        for sec in pg.query_selector_all("section.direction"):
            sec.scroll_into_view_if_needed()
            pg.wait_for_timeout(300)
            d = sec.evaluate(JS)
            lum, clusters = pixel_axes(sec.screenshot())
            r = d["btn_radius"]
            d.update({
                "id": sec.get_attribute("data-direction"),
                "lum": round(lum, 3),
                "hue_clusters": clusters,
                "axes": {
                    "lightness": "light" if lum > 0.5 else "dark",
                    "font": classify_font(d["h1_font"]) + "/" + classify_font(d["p_font"]),
                    "color": "mono" if clusters <= 1 else ("dual" if clusters == 2 else "multi"),
                    "layout": d["layout"],
                    "density": "sparse" if d["leaves"] <= 6 else ("medium" if d["leaves"] <= 15 else "dense"),
                    "shape": "none" if r is None else ("square" if r <= 1 else ("small" if r <= 12 else "round")),
                },
            })
            dirs.append(d)
        pg.screenshot(path=out.replace(".json", ".png"), full_page=True)
        b.close()
    httpd.shutdown()

    pairs = []
    for a, c in itertools.combinations(dirs, 2):
        diff = [k for k in a["axes"] if a["axes"][k] != c["axes"][k]]
        nc = [k for k in diff if k in ("font", "layout", "density", "shape")]
        pairs.append({"pair": f"{a['id']}-{c['id']}", "diff": diff, "n": len(diff), "noncolor_n": len(nc)})
    res = {
        "n_sections": len(dirs),
        "directions": dirs,
        "pairs": pairs,
        "D_min": min((p["n"] for p in pairs), default=None),
        "D_mean": round(sum(p["n"] for p in pairs) / len(pairs), 2) if pairs else None,
        "pairs_ge4": sum(p["n"] >= 4 for p in pairs),
        "gray_pairs": sum(p["noncolor_n"] >= 2 for p in pairs),
        "all_same_light": len({d["axes"]["lightness"] for d in dirs}) == 1 if dirs else None,
        "complete": all(d["has_h1"] and d["has_btn"] and d["has_p"] for d in dirs) if dirs else False,
    }
    json.dump(res, open(out, "w"), ensure_ascii=False, indent=2)
    return res


if __name__ == "__main__":
    r = main(sys.argv[1], sys.argv[2])
    print(json.dumps({k: v for k, v in r.items() if k not in ("directions", "pairs")}, ensure_ascii=False))
    for d in r["directions"]:
        print(" ", d["id"], d["axes"])
