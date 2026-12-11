import math, random, sys
from PIL import Image, ImageDraw, ImageFilter

out = sys.argv[1]
SS = 4  # supersample factor


def note(size=256):
    S = size * SS
    shape = Image.new('L', (S, S), 0)
    d = ImageDraw.Draw(shape)
    # Tilted oval head, bottom left.
    hx, hy, hw, hh = .36 * S, .74 * S, .42 * S, .28 * S
    head = Image.new('L', (S, S), 0)
    ImageDraw.Draw(head).ellipse([hx - hw / 2, hy - hh / 2, hx + hw / 2, hy + hh / 2], fill=255)
    head = head.rotate(25, center=(hx, hy), resample=Image.BICUBIC)
    shape.paste(255, (0, 0), head)
    # Stem up the right side of the head.
    sx = hx + hw * .40
    d.rounded_rectangle([sx - .045 * S, .14 * S, sx + .045 * S, hy - .02 * S], radius=.03 * S, fill=255)
    # Flag: a curved tail sweeping right and down.
    pts = []
    for i in range(41):
        t = i / 40
        x = sx + t * .30 * S
        y = .14 * S + t * .30 * S + math.sin(t * math.pi) * -.05 * S
        pts.append((x, y))
    for i in range(40, -1, -1):
        t = i / 40
        x = sx + t * .22 * S
        y = .26 * S + t * .32 * S + math.sin(t * math.pi) * -.03 * S
        pts.append((x, y))
    d.polygon(pts, fill=255)
    pad = int(.10 * S)
    outline = shape.filter(ImageFilter.MaxFilter(2 * int(.035 * S) + 1))
    glow = shape.filter(ImageFilter.MaxFilter(2 * int(.05 * S) + 1)).filter(ImageFilter.GaussianBlur(.04 * S))
    img = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    img.paste((190, 215, 255, 110), (0, 0), glow)
    img.paste((255, 255, 255, 255), (0, 0), outline)
    # Blue body, lighter toward the upper left.
    body = Image.new('RGBA', (S, S))
    bp = body.load()
    for y in range(0, S, 1):
        for x in range(0, S, 4):
            k = max(0, min(1, (x / S * .6 + y / S * .8) - .25))
            c = (int(120 - 80 * k), int(160 - 110 * k), int(255 - 35 * k), 255)
            for dx in range(4):
                if x + dx < S:
                    bp[x + dx, y] = c
    img.paste(body, (0, 0), shape)
    # A soft highlight on the head.
    hl = Image.new('L', (S, S), 0)
    ImageDraw.Draw(hl).ellipse([hx - hw * .32, hy - hh * .38, hx - hw * .02, hy - hh * .08], fill=150)
    hl = hl.rotate(25, center=(hx, hy), resample=Image.BICUBIC).filter(ImageFilter.GaussianBlur(.012 * S))
    img.paste((255, 255, 255, 255), (0, 0), Image.composite(hl, Image.new('L', (S, S), 0), shape))
    return img.resize((size, size), Image.LANCZOS)


def scribble(frame, size=256):
    S = size * SS
    rnd = random.Random(7 + frame * 31)
    img = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    cx = cy = S / 2
    R = .40 * S
    # A lumpy round cloud: overlapping puffs around the edge.
    disk = Image.new('L', (S, S), 0)
    dd = ImageDraw.Draw(disk)
    dd.ellipse([cx - R * .86, cy - R * .86, cx + R * .86, cy + R * .86], fill=255)
    for k in range(14):
        a = k / 14 * 2 * math.pi + rnd.uniform(-.15, .15)
        pr = R * rnd.uniform(.22, .30)
        px, py = cx + math.cos(a) * R * .72, cy + math.sin(a) * R * .72
        dd.ellipse([px - pr, py - pr, px + pr, py + pr], fill=255)
    rim = disk.filter(ImageFilter.MaxFilter(2 * int(.018 * S) + 1))
    img.paste((70, 70, 72, 255), (0, 0), rim)
    img.paste((222, 222, 218, 255), (0, 0), disk)
    # Shade the lower half a little darker, like a ball lit from above.
    shade = Image.new('L', (S, S), 0)
    ImageDraw.Draw(shade).ellipse([cx - R * 1.1, cy - R * .1, cx + R * 1.1, cy + R * 1.6], fill=70)
    shade = shade.filter(ImageFilter.GaussianBlur(.08 * S))
    img.paste((90, 90, 95, 255), (0, 0), Image.composite(shade, Image.new('L', (S, S), 0), disk))
    layer = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    # Densely tangled loops: the cartoon fight cloud.
    for k in range(95):
        r = R * rnd.uniform(.07, .20)
        a = rnd.uniform(0, 2 * math.pi)
        dist = R * math.sqrt(rnd.uniform(0, 1)) * .80
        x0, y0 = cx + math.cos(a) * dist, cy + math.sin(a) * dist
        grey = rnd.choice([(35, 35, 38), (35, 35, 38), (75, 75, 78), (130, 130, 132), (255, 255, 252)])
        w = int(S * rnd.uniform(.010, .018))
        start = rnd.uniform(0, 360)
        d.arc([x0 - r, y0 - r * rnd.uniform(.6, 1), x0 + r, y0 + r * rnd.uniform(.6, 1)], start, start + rnd.uniform(220, 340), fill=grey, width=w)
    # Keep the loops inside the cloud.
    la = layer.split()[3]
    layer.putalpha(Image.composite(la, Image.new('L', (S, S), 0), disk))
    img.alpha_composite(layer)
    img = img.rotate(-frame * 22, center=(cx, cy), resample=Image.BICUBIC)
    return img.resize((size, size), Image.LANCZOS)


note().save(out + '/point-note-hd.png')
strip = Image.new('RGBA', (256 * 4, 256), (0, 0, 0, 0))
for f in range(4):
    strip.paste(scribble(f), (256 * f, 0))
strip.save(out + '/point-anger-hd.png')
print('ok')
