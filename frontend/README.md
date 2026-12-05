# StockFlow Brand Asset Kit

This kit contains the first premium StockFlow brand direction: a package symbol with flowing cyan motion lines, deep navy foundations and muted-gold wordmark/accent.

## Contents

- `public/branding/` — SVG logo masters and the generated concept image.
- `public/favicon.svg` — scalable browser favicon.
- `public/icons/` — generated PWA icon output (created by the generator).
- `public/manifest.webmanifest` — install metadata.
- `public/social/` — generated social preview cards (created by the generator).
- `public/screenshots/` — locations and capture guidance for real product screenshots.
- `scripts/generate_brand_assets.py` — reproducible PNG, ICO, PWA and social image generator.

## Install and generate

From the frontend root:

```powershell
python -m pip install Pillow
python scripts/generate_brand_assets.py
```

The script uses Pillow and standard-library modules only. It does not require a Windows-specific font; it checks common Windows, Linux and macOS font locations and falls back to Pillow's default font.

## Vite usage

Files in `public/` are served from the site root. For example:

- `public/favicon.svg` is referenced as `/favicon.svg`.
- `public/branding/logo-horizontal.svg` is referenced as `/branding/logo-horizontal.svg`.
- `public/icons/icon-192x192.png` is referenced as `/icons/icon-192x192.png`.

Do not write `/public/` in browser URLs.

## Screenshots

Capture screenshots from the actual running StockFlow application after the relevant pages exist. Do not use the logo concept or social cards as product screenshots.

## Before production

- Replace placeholder canonical URLs in metadata with the actual domain.
- Update `robots.txt` and add a sitemap when public routes/domain are finalized.
- Review the icon at 16×16 and 32×32 in actual browsers.
- Confirm the final logo and typography with the product owner.
- Add a proper maskable icon safe zone and test installation on target devices.
