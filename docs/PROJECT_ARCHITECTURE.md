# Project Architecture — Valuable Properties

## Django Apps
1. `config/`: Settings (SQLite local + `DATABASE_URL` PostgreSQL ready), root URLs, WSGI.
2. `core/`: Homepage (`/`), About Us (`/about/`), `Testimonial` model, global `company_context` processor, and `seed_demo_data` management command.
3. `properties/`: `Property` and `PropertyImage` models, listing view (`/properties/`) with multi-criteria search/sidebar filtering/sorting/pagination, and detail view (`/properties/<slug>/`) with dynamic specs, gallery, and property-specific enquiries.
4. `projects/`: `Project` model (`Ongoing`, `Completed`, `Upcoming`), status-tabbed listing (`/projects/`), and project detail view (`/projects/<slug>/`).
5. `enquiries/`: `Enquiry` model, `EnquiryForm` (phone/name validation + honeypot spam protection), `/contact/` page, and `/contact/quick/` footer endpoint.

## Templates & Static Assets
- Base layout: `templates/base.html`
- Shared partials: `header.html`, `footer.html`, `property_card.html`, `project_card.html`, `whatsapp_float.html`
- Styles & JS: `static/css/styles.css`, `static/js/cursor.js`, `static/js/main.js`, `static/images/`
