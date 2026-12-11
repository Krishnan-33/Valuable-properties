# AI Development Guide — Valuable Properties

## Visual Source of Truth
Future AI agents MUST maintain strict visual parity with the approved composite design and `docs/DESIGN_SYSTEM.md`. Do not revert to generic templates, do not hide the native cursor, and do not modify or recreate `static/images/logo.png`.

## What Must Never Change
- Original Valuable Properties logo (`static/images/logo.png`) proportions and colors.
- Approved palette (`#F5F1ED`, `#813B2E`, `#BB8056`, `#242321`, `#FFFFFF`).
- Native cursor visibility (`body { cursor: auto; }`) alongside the dot + lerp ring cursor.
- Prefilled WhatsApp links (`whatsapp_float.html` and `properties/detail.html`).

## Common Tasks
- **Add Properties**: Add records via Django Admin (`/admin/`) or update `core/management/commands/seed_demo_data.py` and run `python manage.py seed_demo_data`.
- **Add Pages**: Create a view in the relevant app, register a URL pattern, and extend `templates/base.html`.
- **Modify Styling**: Update CSS custom properties and classes in `static/css/styles.css`.
