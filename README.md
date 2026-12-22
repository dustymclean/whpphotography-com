# WHP Photography – website source

A responsive, original photo-led website draft for whpphotography.com. Open index.html to preview. The images are curated web-size copies of Hunter's supplied photos; originals are untouched. No stock imagery or claimed prior client testimonials are used.

## Before launch
- Confirm Hunter's public Cal.com **event** booking URL, then set window.WHP_BOOKING_URL inside assets/booking-config.js. Test the embedded calendar, direct link, real availability, confirmations, pricing and inquiry fallback. The site will NOT use Dusty's calendar.
- Confirm bookings@whpphotography.com accepts mail, and 662-209-8888 is the intended public phone.
- Review all family/child photos and obtain appropriate permission for public portfolio use. Keep names, exact location and original EXIF data private.
- Review session categories, fees, contract, cancellation and delivery wording. No prices, reviews, credentials or guarantees have been fabricated.
- Transfer these page designs, images, alt text, title tags and metadata into Zoho Sites Neo; the files are a portable HTML implementation, not a Zoho native import package. Use native page paths and canonical URLs as deployed, not the .html paths if changed, and regenerate sitemap.
- Map whpphotography.com to Zoho using the actual DNS values supplied by Zoho; preserve all mail MX, SPF, DKIM and verification records. No DNS changes have been made.
- Confirm SSL and www redirect; test mobile navigation, calendar, forms, image loads and Search Console verification. Submit sitemap after publication.
- Review privacy wording and legal requirements before publishing; this is draft site copy, not legal advice.

## Asset details
- 18 selected photos, web-size originals and lazy-loaded thumbnails.
- All photos compressed and metadata stripped for performance and privacy.
- Accessible modal gallery with filters, mobile nav, SEO metadata, sitemap, robots.txt, and structured service/FAQ data.
- The design deliberately presents only the actual December portrait collection; additional services are offered by inquiry rather than fabricated portfolio examples.

## Zoho deployment
Zoho Sites draft: William Hunter Porter Photography, site ID 952140596. The original editor URL returned HTTP 403 to the cloud browser. The currently connected Sites MCP is read-only; enable create/update page, update theme/template, upload assets, domain and publish actions to transfer this design.

## Prices
`tools/prices.json` holds each service's starting price. Keep it equal to the price on cal.com/hunterporter/<slug>, then run `python3 tools/sync-prices.py` and `python3 tools/validate-seo.py`.
