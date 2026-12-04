# -*- coding: utf-8 -*-
"""移除 pptx 内嵌字体（体积杀手），保持其余结构不变。
用法: python tools/strip_fonts.py templates/xxx/deck.pptx [--out 新路径]
"""
import sys, os, re, zipfile, shutil

def strip(src, out=None):
    out = out or src
    tmp = out + ".tmp"
    zin = zipfile.ZipFile(src, "r")
    names = zin.namelist()
    pres = zin.read("ppt/presentation.xml").decode("utf-8")
    rels = zin.read("ppt/_rels/presentation.xml.rels").decode("utf-8")

    dropped_ids = set()
    for m in re.finditer(r'<Relationship[^>]*/>', rels):
        tag = m.group(0)
        if 'Target="fonts/' in tag:
            rid = re.search(r'Id="([^"]+)"', tag).group(1)
            dropped_ids.add(rid)

    new_rels = re.sub(r'<Relationship[^>]*Target="fonts/[^"]*"[^>]*/>', '', rels)
    new_pres = re.sub(r'<p:embeddedFontLst>.*?</p:embeddedFontLst>', '', pres, flags=re.S)
    new_pres = re.sub(r'<p:embeddedFontLst/>', '', new_pres)

    removed = 0
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
        for info in zin.infolist():
            n = info.filename
            if n.startswith("ppt/fonts/"):
                removed += 1
                continue
            if n == "ppt/presentation.xml":
                zout.writestr(info, new_pres.encode("utf-8"))
            elif n == "ppt/_rels/presentation.xml.rels":
                zout.writestr(info, new_rels.encode("utf-8"))
            else:
                zout.writestr(info, zin.read(n))
    zin.close()
    shutil.move(tmp, out)
    return removed

if __name__ == "__main__":
    src = sys.argv[1]
    before = os.path.getsize(src) / 1048576
    n = strip(src)
    after = os.path.getsize(src) / 1048576
    print("%-40s %6.1f MB -> %6.1f MB  (dropped %d font parts)" % (os.path.basename(src), before, after, n))
