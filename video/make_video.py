# 天珠鑑定活動影片產生器：1080x1920 直式、30fps、約 35 秒
import subprocess, math, wave, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps

U = '/root/.claude/uploads/765b26d6-5c5f-5d85-a8a5-1d25311e323b/'
OUT = sys.argv[1]
SCR = '/tmp/claude-0/-home-user-1003/765b26d6-5c5f-5d85-a8a5-1d25311e323b/scratchpad/'
W, H, FPS = 1080, 1920, 30
FADE = 0.45
SERIF = '/usr/share/fonts/opentype/noto/NotoSerifCJK-Black.ttc'
SANS = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
GOLD = (236, 196, 110)
RED = (150, 28, 24)

def font(p, s, idx=3):
    return ImageFont.truetype(p, s, index=idx)

def load(name):
    return ImageOps.exif_transpose(Image.open(U + name)).convert('RGB')

def contain_on_blur(img, box_h=H, zoom_max=1.07):
    """背景：放大模糊；前景：等比縮放置中（預留放大空間）"""
    bg = ImageOps.fit(img, (W, H)).filter(ImageFilter.GaussianBlur(40))
    bg = Image.blend(bg, Image.new('RGB', (W, H), (12, 8, 6)), 0.55)
    s = min(W / img.width, box_h / img.height) * zoom_max
    fg = img.resize((int(img.width * s), int(img.height * s)), Image.LANCZOS)
    return bg, fg

def text_center(d, y, txt, f, fill, stroke=6, sfill=(20, 10, 5)):
    w = d.textlength(txt, font=f)
    d.text(((W - w) / 2, y), txt, font=f, fill=fill, stroke_width=stroke, stroke_fill=sfill)

def band(d, y0, y1, a=170):
    d.rectangle([0, y0, W, y1], fill=(15, 8, 4, a))
    d.line([60, y0 + 10, W - 60, y0 + 10], fill=GOLD + (255,), width=3)
    d.line([60, y1 - 10, W - 60, y1 - 10], fill=GOLD + (255,), width=3)

def tag(d, x, y, txt, f):
    w = d.textlength(txt, font=f)
    d.rounded_rectangle([x, y, x + w + 50, y + f.size + 34], 14, fill=RED + (235,), outline=GOLD + (255,), width=3)
    d.text((x + 25, y + 12), txt, font=f, fill=(255, 240, 210))

# ---------- 每個場景：圖片 + 文字 ----------
def ov_std(top_tag, title, sub, note=None):
    o = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(o)
    band(d, 120, 400)
    tag(d, 70, 150, top_tag, font(SANS, 40))
    text_center(d, 245, title, font(SERIF, 78), GOLD)
    band(d, 1560, 1800)
    text_center(d, 1600, sub, font(SANS, 54), (255, 245, 225), stroke=4)
    if note:
        text_center(d, 1690, note, font(SANS, 38), (230, 210, 170), stroke=3)
    return o

scenes = []  # (秒數, 背景, 前景, 疊字, 運鏡方向)
def add(dur, name, ov, direction=1, box_h=1180):
    bg, fg = contain_on_blur(load(name), box_h)
    scenes.append(dict(dur=dur, bg=bg, fg=fg, ov=ov, dir=direction))

# 1. 片頭：海報
o = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(o)
d.rectangle([0, 1640, W, 1920], fill=(15, 8, 4, 210))
text_center(d, 1665, '活動精彩回顧', font(SERIF, 86), GOLD)
text_center(d, 1790, '2026.10.29（四）・古亭麥當勞', font(SANS, 44), (255, 240, 215), stroke=3)
add(4.5, 'bb3bce51-image.png', o, 1, box_h=1600)

# 2. 理事長示範
add(3.6, 'e5813956-image.jpg', ov_std('專家親授', '王理事長 親自示範', '帶著放大鏡與手電筒', '從細節讀出天珠的年代'), -1)

# 3. 顯微設備
add(3.4, '0bff6df2-image.jpg', ov_std('科學化工具', '數位顯微・即時投影', '放大看、一起看', '大家同步在平板上觀察'), 1)

# 4. 老鑽孔凹槽
add(3.4, '1a94ff17-image.jpg', ov_std('觀察重點 ①', '看孔：鑽孔痕跡', '老鑽孔凹槽', '孔口的磨損與弧度藏著年代線索'), -1)

# 5. 老鑽孔
add(3.4, 'ff1382e2-image.jpg', ov_std('觀察重點 ①', '看孔：孔道螺旋紋', '老鑽孔內壁', '工具與工法，會留下不同紋路'), 1)

# 6. 風化紋對比（左右並排）
def compare_scene(dur):
    a = load('7604ba10-image.jpg'); b = load('a994fe3a-image.jpg')
    bg = ImageOps.fit(a, (W, H)).filter(ImageFilter.GaussianBlur(40))
    bg = Image.blend(bg, Image.new('RGB', (W, H), (12, 8, 6)), 0.6)
    pw, ph = 520, 1000
    canvas = bg.copy()
    for i, im in enumerate([a, b]):
        p = ImageOps.fit(im, (pw, ph), centering=(0.55, 0.5))
        x = 20 + i * (pw + 0)
        canvas.paste(p, (x + i * 0, 470))
    o = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(o)
    band(d, 120, 400)
    tag(d, 70, 150, '觀察重點 ②', font(SANS, 40))
    text_center(d, 245, '看表面：風化紋', font(SERIF, 78), GOLD)
    d.rectangle([20, 470, 540, 1470], outline=GOLD + (255,), width=5)
    d.rectangle([540, 470, 1060, 1470], outline=(220, 70, 60, 255), width=5)
    f = font(SANS, 44)
    for x, t, c in [(280, '○ 自然老風化', (140, 220, 140)), (800, '× 滾筒人工', (255, 120, 110))]:
        w = d.textlength(t, font=f)
        d.text((x - w / 2, 1490), t, font=f, fill=c, stroke_width=4, stroke_fill=(10, 5, 2))
    band(d, 1590, 1800)
    text_center(d, 1625, '自然風化：深淺不一、走向隨機', font(SANS, 44), (255, 245, 225), stroke=3)
    text_center(d, 1700, '人工滾筒：圈狀均勻、過於規律', font(SANS, 44), (255, 245, 225), stroke=3)
    scenes.append(dict(dur=dur, bg=canvas, fg=None, ov=o, dir=1))
compare_scene(5.0)

# 7. 老提油玉髓
add(3.6, '9511e3aa-image.jpg', ov_std('觀察重點 ③', '看質地：透光觀察', '老提油玉髓', '打光看色層、紋理與內部結構'), -1, box_h=900)

# 8. 早期電木（鑲嵌）
add(3.6, '83c4912d-image.jpg', ov_std('觀察重點 ④', '看材質：鑲嵌戒面', '早期電木材質', '鑲在銀座裡，更要看清楚本體'), 1)

# 9. 實物上手
add(3.4, 'd8bad14a-image.jpg', ov_std('實物上手', '會員藏品 現場鑑賞', '至純天珠 × 鑲蝕天珠', '一顆一顆看、一點一點學'), -1, box_h=1000)

# 10. 片尾
o = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(o)
d.rectangle([0, 0, W, H], fill=(10, 5, 2, 150))
d.rectangle([90, 520, W - 90, 1400], outline=GOLD + (255,), width=4)
d.rectangle([110, 540, W - 110, 1380], outline=GOLD + (160,), width=2)
text_center(d, 610, '鑑古識真', font(SERIF, 120), GOLD, stroke=8)
text_center(d, 780, '交流分享・共賞文化之美', font(SERIF, 62), (255, 238, 205))
d.line([250, 900, W - 250, 900], fill=GOLD + (255,), width=3)
text_center(d, 950, '中華傳統文化推廣協會', font(SERIF, 66), GOLD)
text_center(d, 1060, '天珠之美・傳承經典・收藏有道', font(SANS, 44), (240, 220, 180), stroke=3)
text_center(d, 1200, '下一場，歡迎帶著你的收藏來！', font(SANS, 48), (255, 250, 235), stroke=4)
add(4.6, 'c7f68249-image.jpg', o, 1)

TOTAL = sum(s['dur'] for s in scenes) - FADE * (len(scenes) - 1)
starts, t = [], 0.0
for s in scenes:
    starts.append(t); t += s['dur'] - FADE

def ease(x):
    return 0.5 - 0.5 * math.cos(math.pi * min(max(x, 0), 1))

def render(i, lt):
    s = scenes[i]; p = lt / s['dur']
    img = s['bg'].copy()
    if s['fg'] is not None:
        fg = s['fg']; z = 1.0 + 0.065 * (p if s['dir'] > 0 else 1 - p)
        cw, ch = int(fg.width / 1.07 * z), int(fg.height / 1.07 * z)
        f2 = fg.resize((cw, ch), Image.BILINEAR)
        img.paste(f2, ((W - cw) // 2, (H - ch) // 2 + 60 * 0))
    else:
        z = 1.0 + 0.04 * p
        big = img.resize((int(W * z), int(H * z)), Image.BILINEAR)
        img = big.crop(((big.width - W) // 2, (big.height - H) // 2, (big.width - W) // 2 + W, (big.height - H) // 2 + H))
    a = ease((lt - 0.25) / 0.5)
    ov = s['ov']
    if a < 1:
        ov = ov.copy(); ov.putalpha(ov.getchannel('A').point(lambda v: int(v * a)))
    img.paste(ov, (0, 0), ov)
    return img

n = int(round(TOTAL * FPS))
ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                       '-r', str(FPS), '-i', '-', '-i', SCR + 'music.wav', '-c:v', 'libx264', '-preset', 'medium',
                       '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-shortest',
                       '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
for k in range(n):
    tt = k / FPS
    i = max(j for j in range(len(scenes)) if starts[j] <= tt + 1e-9)
    fr = render(i, tt - starts[i])
    if i > 0 and tt - starts[i] < FADE:
        prev = render(i - 1, tt - starts[i - 1])
        fr = Image.blend(prev, fr, (tt - starts[i]) / FADE)
    if tt < 0.4: fr = Image.blend(Image.new('RGB', (W, H)), fr, tt / 0.4)
    if tt > TOTAL - 0.6: fr = Image.blend(Image.new('RGB', (W, H)), fr, max(0, (TOTAL - tt) / 0.6))
    ff.stdin.write(fr.tobytes())
ff.stdin.close(); ff.wait()
print('duration', TOTAL, 'frames', n)
