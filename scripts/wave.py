#!/usr/bin/env python3
"""给 github-profile-3d-contrib 生成的 3D 日历加“波浪起伏”循环动画。

原图柱子只在加载时从地面升起一次（dur=3s, repeatCount=1）。本脚本在升起结束后，
给每根有贡献的柱子追加一段无限循环的轻微起伏动画，并按所在周（x 坐标）错开相位，
形成从左到右扫过的波浪。用法：python3 scripts/wave.py profile-3d-contrib/*.svg
"""
import re
import sys

GROW = 3.0      # 原升起动画时长（秒）
PERIOD = 3.2    # 一次起伏的时长
SWEEP = 2.4     # 波浪从最左扫到最右的时间差
AMP = 0.28      # 起伏幅度 = 柱高增量 × AMP
MIN_AMP = 2.5
SPLINE = 'calcMode="spline" keyTimes="0;0.5;1" keySplines="0.45 0 0.55 1;0.45 0 0.55 1"'

BAR = re.compile(
    r'<g transform="translate\(([\d.]+) ([\d.]+)\)">'
    r'<animateTransform attributeName="transform" type="translate" '
    r'values="[\d.]+ ([\d.]+);[\d.]+ ([\d.]+)" dur="3s" repeatCount="1"></animateTransform>'
    r'(.*?)</g>', re.S)
HEIGHT = re.compile(r'<animate attributeName="height" values="([\d.]+);([\d.]+)" dur="3s" repeatCount="1"></animate>')


def process(svg: str) -> str:
    if 'data-wave="1"' in svg:
        return svg
    bars = list(BAR.finditer(svg))
    if not bars:
        return svg
    xs = [float(m.group(1)) for m in bars]
    lo, hi = min(xs), max(xs) or 1

    def repl(m):
        x, y, y0, y1, inner = float(m.group(1)), m.group(2), float(m.group(3)), float(m.group(4)), m.group(5)
        amp = max(MIN_AMP, (y0 - y1) * AMP)
        begin = f'{GROW + (x - lo) / max(hi - lo, 1) * SWEEP:.2f}s'
        common = f'dur="{PERIOD}s" begin="{begin}" repeatCount="indefinite" {SPLINE}'
        move = (f'<animateTransform attributeName="transform" type="translate" '
                f'values="{x:g} {y1:g};{x:g} {y1 - amp:.2f};{x:g} {y1:g}" {common}></animateTransform>')
        inner = HEIGHT.sub(lambda h: h.group(0) +
                           f'<animate attributeName="height" values="{h.group(2)};{float(h.group(2)) + amp:.2f};{h.group(2)}" {common}></animate>',
                           inner)
        head = m.group(0)[:m.group(0).index('</animateTransform>') + len('</animateTransform>')]
        return f'{head}{move}{inner}</g>'

    svg = BAR.sub(repl, svg)
    return svg.replace('<svg ', '<svg data-wave="1" ', 1)


if __name__ == "__main__":
    for path in sys.argv[1:]:
        with open(path, encoding="utf-8") as f:
            src = f.read()
        out = process(src)
        with open(path, "w", encoding="utf-8") as f:
            f.write(out)
        print(f"{path}: {'已加波浪动画' if out != src else '无变化'}")
