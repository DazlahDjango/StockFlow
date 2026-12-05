"""Generate StockFlow raster brand assets from the canonical brand palette.

Run from the frontend root:
    python scripts/generate_brand_assets.py

Requires Pillow:
    python -m pip install Pillow
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT / "public"
ICONS = PUBLIC / "icons"
SOCIAL = PUBLIC / "social"

NAVY = "#0B1220"
NAVY_2 = "#111C2E"
GOLD = "#C6A15B"
GOLD_DARK = "#A77F3F"
GOLD_LIGHT = "#D8B66F"
CYAN = "#22D3EE"
WHITE = "#F1F5F9"
MUTED = "#94A3B8"


def font_path(bold: bool = False) -> str | None:
    candidates = (
        ["C:/Windows/Fonts/arialbd.ttf", "C:/Windows/Fonts/segoeuib.ttf"]
        if bold else
        ["C:/Windows/Fonts/arial.ttf", "C:/Windows/Fonts/segoeui.ttf"]
    )
    candidates += [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/Library/Fonts/Arial Bold.ttf" if bold else "/Library/Fonts/Arial.ttf",
    ]
    return next((p for p in candidates if Path(p).exists()), None)


def get_font(size: int, bold: bool = False):
    path = font_path(bold)
    return ImageFont.truetype(path, size) if path else ImageFont.load_default()


def draw_mark(size: int, background: str = NAVY, padding_ratio: float = 0.08) -> Image.Image:
    """Draw a crisp square StockFlow app mark at the requested size."""
    scale = 4
    s = size * scale
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    p = int(s * padding_ratio)
    radius = int(s * 0.22)
    d.rounded_rectangle((p, p, s-p, s-p), radius=radius, fill=background)

    # Package: top, left and right faces.
    d.polygon([(s*.25,s*.36),(s*.50,s*.22),(s*.76,s*.36),(s*.50,s*.51)], fill=GOLD)
    d.polygon([(s*.25,s*.36),(s*.50,s*.51),(s*.50,s*.77),(s*.25,s*.62)], fill=GOLD_DARK)
    d.polygon([(s*.50,s*.51),(s*.76,s*.36),(s*.76,s*.62),(s*.50,s*.77)], fill=GOLD_LIGHT)
    d.line([(s*.38,s*.29),(s*.63,s*.43)], fill="#F4E5C2", width=max(2,int(s*.018)))

    # Flow lines form the lower sweep of the S.
    w1, w2 = max(2,int(s*.055)), max(2,int(s*.032))
    d.arc((s*.08,s*.48,s*.72,s*.91), 15, 165, fill=CYAN, width=w1)
    d.arc((s*.12,s*.58,s*.64,s*.94), 15, 150, fill=CYAN, width=w2)
    im = im.resize((size,size), Image.Resampling.LANCZOS)
    return im


def make_social_card(path: Path, title: str, subtitle: str):
    w, h = 1200, 630
    im = Image.new("RGB", (w,h), NAVY)
    d = ImageDraw.Draw(im)
    # restrained decorative panel and accent rule
    d.rounded_rectangle((735,65,1135,565), radius=46, fill=NAVY_2, outline="#26364D", width=3)
    mark = draw_mark(330)
    im.paste(mark, (787,165), mark)
    d.rounded_rectangle((70,82,82,548), radius=6, fill=GOLD)
    d.text((125,170), "Stock", font=get_font(88, True), fill=WHITE)
    stock_w = d.textbbox((125,170), "Stock", font=get_font(88, True))[2]
    d.text((stock_w+132,170), "Flow", font=get_font(88, True), fill=GOLD)
    d.text((130,300), title, font=get_font(34, True), fill=WHITE)
    d.text((130,365), subtitle, font=get_font(24), fill=MUTED)
    im.save(path, quality=95)


def main():
    ICONS.mkdir(parents=True, exist_ok=True)
    SOCIAL.mkdir(parents=True, exist_ok=True)

    # Browser favicon sizes and multi-resolution ICO.
    for n in (16, 32, 48):
        draw_mark(n).save(PUBLIC / f"favicon-{n}x{n}.png")
    ico_master = draw_mark(256)
    ico_master.save(PUBLIC / "favicon.ico", format="ICO", sizes=[(16,16),(32,32),(48,48)])

    # Apple and PWA icons.
    for n in (72, 96, 128, 144, 152, 180, 192, 384, 512):
        icon = draw_mark(n)
        if n == 180:
            icon.save(PUBLIC / "apple-touch-icon.png")
        if n in (72,96,128,144,152,192,384,512):
            icon.save(ICONS / f"icon-{n}x{n}.png")

    # Maskable icon: larger safe-zone padding.
    draw_mark(512, padding_ratio=0.18).save(ICONS / "icon-512x512-maskable.png")

    # Social preview images; these are brand cards, not application screenshots.
    make_social_card(SOCIAL / "og-image.png", "Inventory & business operations", "Know your stock. Control your operations.")
    make_social_card(SOCIAL / "twitter-card.png", "Inventory & business operations", "Know your stock. Control your operations.")

    print("StockFlow brand assets generated.")
    print(f"Output: {PUBLIC}")


if __name__ == "__main__":
    main()
