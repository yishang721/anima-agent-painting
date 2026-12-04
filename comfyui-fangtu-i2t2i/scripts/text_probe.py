# -*- coding: utf-8 -*-
"""漫画/插画文字区域探测（Manga109 YOLO26s-seg）

用途：在不看画面的前提下，量化每张图的文字占比，供训练集清洗与仿图成品验收使用。
输出：逐文件 JSON + 分档统计。不产出任何图像，不做内容判断。

模型：ShadowB/Manga109-panel-balloon-text-yolov26-segmentation（MIT）
      类别 = frame / text / balloon；text 为所有可见文字区域（气泡内 + 气泡外悬浮字）。

用法：
  python text_probe.py --dir <图片目录> [--out probe.json] [--imgsz 1280] [--conf 0.25] [--limit N]
"""
import os, sys, json, glob, argparse, time

MODEL = r'<YOLO_MODEL>'
EXTS = ('.jpg', '.jpeg', '.png', '.webp', '.bmp')

TIERS = [(0, 0), (0, 1), (1, 3), (3, 6), (6, 15), (15, 100)]


def tier_of(pct):
    if pct <= 0:
        return '0 无文字'
    if pct < 1:
        return '1 微量 <1%'
    if pct < 3:
        return '2 少量 1-3%'
    if pct < 6:
        return '3 明显 3-6%'
    if pct < 15:
        return '4 大量 6-15%'
    return '5 极多 >15%'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dir', required=True)
    ap.add_argument('--out', default=None)
    ap.add_argument('--imgsz', type=int, default=1280)
    ap.add_argument('--conf', type=float, default=0.25)
    ap.add_argument('--iou', type=float, default=0.7)
    ap.add_argument('--device', default=None)
    ap.add_argument('--limit', type=int, default=0)
    ap.add_argument('--quiet', action='store_true')
    a = ap.parse_args()

    from ultralytics import YOLO

    files = sorted(f for f in glob.glob(os.path.join(a.dir, '*')) if os.path.splitext(f)[1].lower() in EXTS)
    if a.limit:
        files = files[:a.limit]
    if not files:
        print('没有图片')
        return 1

    m = YOLO(MODEL)
    names = m.names
    text_ids = [k for k, v in names.items() if v == 'text']
    ball_ids = [k for k, v in names.items() if v == 'balloon']
    frame_ids = [k for k, v in names.items() if v == 'frame']

    rows = []
    t0 = time.time()
    for i, p in enumerate(files, 1):
        try:
            r = m.predict(p, imgsz=a.imgsz, conf=a.conf, iou=a.iou,
                          device=a.device, verbose=False)[0]
        except Exception as e:
            rows.append(dict(name=os.path.basename(p), err=type(e).__name__))
            continue
        h, w = r.orig_shape
        area = float(w * h)
        ta = ba = 0.0
        nf = nt = nb = 0
        if r.boxes is not None and len(r.boxes):
            xy = r.boxes.xyxy.cpu().numpy()
            cl = r.boxes.cls.cpu().numpy().astype(int)
            for b, k in zip(xy, cl):
                ar = max(0.0, (b[2] - b[0])) * max(0.0, (b[3] - b[1])) / area
                if k in text_ids:
                    ta += ar; nt += 1
                elif k in ball_ids:
                    ba += ar; nb += 1
                elif k in frame_ids:
                    nf += 1
        rows.append(dict(name=os.path.basename(p), w=w, h=h,
                         text_pct=round(ta * 100, 3), balloon_pct=round(ba * 100, 3),
                         n_text=nt, n_balloon=nb, n_frame=nf))
        if not a.quiet and i % 100 == 0:
            print('  %d/%d  %.0fs' % (i, len(files), time.time() - t0), flush=True)

    ok = [r for r in rows if 'text_pct' in r]
    bad = [r for r in rows if 'text_pct' not in r]

    tally = {}
    for r in ok:
        k = tier_of(r['text_pct'])
        tally[k] = tally.get(k, 0) + 1

    grid = sum(1 for r in ok if r['n_frame'] >= 2)
    print('\n扫描 %d 张 ｜ 成功 %d ｜ 失败 %d' % (len(files), len(ok), len(bad)))
    print('多宫格（frame>=2）: %d 张  %.1f%%' % (grid, grid / max(1, len(ok)) * 100))
    print('\n文字面积占比分档：')
    for lbl in ['0 无文字', '1 微量 <1%', '2 少量 1-3%',
                '3 明显 3-6%', '4 大量 6-15%', '5 极多 >15%']:
        n = tally.get(lbl, 0)
        print('   %-14s %4d  %5.1f%%' % (lbl, n, n / max(1, len(ok)) * 100))

    out = a.out or os.path.join(a.dir, '_text_probe.json')
    json.dump(dict(model=os.path.basename(MODEL), imgsz=a.imgsz, conf=a.conf,
                   total=len(files), ok=len(ok), tally=tally,
                   grid_frames=grid, rows=rows),
              open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('\n明细:', out)
    return 0


if __name__ == '__main__':
    sys.exit(main())
