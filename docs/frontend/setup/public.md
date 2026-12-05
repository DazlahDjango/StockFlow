@(
  "public/favicon.ico",
  "public/favicon.svg",
  "public/favicon-16x16.png",
  "public/favicon-32x32.png",
  "public/apple-touch-icon.png",
  "public/icons/icon-72x72.png",
  "public/icons/icon-96x96.png",
  "public/icons/icon-128x128.png",
  "public/icons/icon-144x144.png",
  "public/icons/icon-152x152.png",
  "public/icons/icon-192x192.png",
  "public/icons/icon-384x384.png",
  "public/icons/icon-512x512.png",
  "public/branding/logo.svg",
  "public/branding/logo-dark.svg",
  "public/branding/logo-light.svg",
  "public/branding/logo-icon.svg",
  "public/branding/logo-horizontal.svg",
  "public/branding/logo-wordmark.svg",
  "public/screenshots/desktop/dashboard.png",
  "public/screenshots/desktop/inventory.png",
  "public/screenshots/desktop/procurement.png",
  "public/screenshots/desktop/reporting.png",
  "public/screenshots/mobile/dashboard.png",
  "public/screenshots/mobile/inventory.png",
  "public/social/og-image.png",
  "public/social/twitter-card.png",
  "public/social/banner.png",
  "public/illustrations/empty-inventory.svg",
  "public/illustrations/empty-search.svg",
  "public/illustrations/empty-notifications.svg",
  "public/illustrations/error-404.svg",
  "public/manifest.webmanifest",
  "public/robots.txt",
  "public/site.webmanifest",
  "scripts/generate_brand_assets.py"
) | ForEach-Object { New-Item -ItemType File -Path $_ -Force | Out-Null }




frontend/
│
├── public/
│   │
│   ├── favicon.ico
│   ├── favicon.svg
│   ├── favicon-16x16.png
│   ├── favicon-32x32.png
│   ├── apple-touch-icon.png
│   │
│   ├── icons/
│   │   ├── icon-72x72.png
│   │   ├── icon-96x96.png
│   │   ├── icon-128x128.png
│   │   ├── icon-144x144.png
│   │   ├── icon-152x152.png
│   │   ├── icon-192x192.png
│   │   ├── icon-384x384.png
│   │   └── icon-512x512.png
│   │
│   ├── branding/
│   │   ├── logo.svg
│   │   ├── logo-dark.svg
│   │   ├── logo-light.svg
│   │   ├── logo-icon.svg
│   │   ├── logo-horizontal.svg
│   │   └── logo-wordmark.svg
│   │
│   ├── screenshots/
│   │   ├── desktop/
│   │   │   ├── dashboard.png
│   │   │   ├── inventory.png
│   │   │   ├── procurement.png
│   │   │   └── reporting.png
│   │   │
│   │   └── mobile/
│   │       ├── dashboard.png
│   │       └── inventory.png
│   │
│   ├── social/
│   │   ├── og-image.png
│   │   ├── twitter-card.png
│   │   └── banner.png
│   │
│   ├── illustrations/
│   │   ├── empty-inventory.svg
│   │   ├── empty-search.svg
│   │   ├── empty-notifications.svg
│   │   └── error-404.svg
│   │
│   ├── manifest.webmanifest
│   ├── robots.txt
│   └── site.webmanifest
│
└── scripts/
    └── generate_brand_assets.py
