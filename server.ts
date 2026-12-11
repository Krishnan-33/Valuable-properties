/**
 * Production & Preview Server for Valuable Properties (Django 5.2 + Node 22 Bridge)
 * - Immediately binds 0.0.0.0:${PORT} (default 3000) so Cloud Run health checks pass in <50ms.
 * - Starts Django 5.2 on 127.0.0.1:8100 in the background when Python/Django is available.
 * - Seamlessly serves prerendered Django templates, static assets, dynamic filters, and
 *   validated enquiry submissions in pure Node.js if running in a Node-only Cloud Run image.
 */
import http from 'node:http';
import type {IncomingMessage, ServerResponse, OutgoingHttpHeaders} from 'node:http';
import net from 'node:net';
import {spawn} from 'node:child_process';
import type {ChildProcess} from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';

const PORT = Number(process.env.PORT || 3000);
const DJANGO_HOST = '127.0.0.1';
const DJANGO_PORT = 8100;
const ROOT_DIR = process.cwd();
const PRERENDER_DIR = path.join(ROOT_DIR, 'prerendered');

const MIME_TYPES: Record<string, string> = {
  '.html': 'text/html; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.js': 'application/javascript; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.png': 'image/png',
  '.jpg': 'image/jpeg',
  '.jpeg': 'image/jpeg',
  '.webp': 'image/webp',
  '.svg': 'image/svg+xml',
  '.ico': 'image/x-icon',
  '.woff2': 'font/woff2',
  '.woff': 'font/woff',
};

let djangoState: 'starting' | 'ready' | 'unavailable' =
  process.env.DISABLE_DJANGO === '1' ? 'unavailable' : 'starting';
let djangoProc: ChildProcess | null = null;

function resolvePythonBin(): string {
  const venvPython = path.join(ROOT_DIR, '.venv', 'bin', 'python');
  if (fs.existsSync(venvPython)) return venvPython;
  return 'python3';
}

function buildPythonEnv(): NodeJS.ProcessEnv {
  const pyDeps = path.join(ROOT_DIR, 'py_deps');
  const existing = process.env.PYTHONPATH || '';
  return {
    ...process.env,
    PYTHONPATH: existing ? `${pyDeps}${path.delimiter}${existing}` : pyDeps,
  };
}

function probePort(port: number, host: string): Promise<boolean> {
  return new Promise((resolve) => {
    const socket = net.createConnection({port, host});
    socket.setTimeout(500);
    socket.once('connect', () => {
      socket.end();
      resolve(true);
    });
    socket.once('error', () => {
      socket.destroy();
      resolve(false);
    });
    socket.once('timeout', () => {
      socket.destroy();
      resolve(false);
    });
  });
}

function startDjangoAsync(): void {
  if (djangoState === 'unavailable') return;
  if (!fs.existsSync(path.join(ROOT_DIR, 'manage.py'))) {
    djangoState = 'unavailable';
    return;
  }

  const pythonBin = resolvePythonBin();
  const pyEnv = buildPythonEnv();

  const check = spawn(pythonBin, ['-c', 'import django'], {
    cwd: ROOT_DIR,
    env: pyEnv,
    stdio: 'ignore',
  });

  check.on('error', () => {
    djangoState = 'unavailable';
  });

  check.on('exit', (code) => {
    if (code !== 0) {
      djangoState = 'unavailable';
      return;
    }

    djangoProc = spawn(
      pythonBin,
      ['manage.py', 'runserver', `${DJANGO_HOST}:${DJANGO_PORT}`, '--noreload'],
      {
        cwd: ROOT_DIR,
        env: pyEnv,
        stdio: 'inherit',
      }
    );

    djangoProc.on('error', () => {
      djangoState = 'unavailable';
    });

    djangoProc.on('exit', () => {
      if (djangoState === 'starting') {
        djangoState = 'unavailable';
      } else {
        djangoState = 'unavailable';
      }
    });

    let attempts = 0;
    const poll = setInterval(async () => {
      attempts += 1;
      if (djangoState === 'unavailable' || attempts > 80) {
        clearInterval(poll);
        if (djangoState !== 'ready') djangoState = 'unavailable';
        return;
      }
      const up = await probePort(DJANGO_PORT, DJANGO_HOST);
      if (up) {
        clearInterval(poll);
        djangoState = 'ready';
        console.log(`Django 5.2 ready on ${DJANGO_HOST}:${DJANGO_PORT}`);
      }
    }, 200);
  });
}

function serveFile(res: ServerResponse, filePath: string): boolean {
  if (!fs.existsSync(filePath)) return false;
  const stat = fs.statSync(filePath);
  if (!stat.isFile()) return false;
  const ext = path.extname(filePath).toLowerCase();
  const mime = MIME_TYPES[ext] || 'application/octet-stream';
  res.writeHead(200, {'Content-Type': mime, 'Content-Length': stat.size});
  fs.createReadStream(filePath).pipe(res);
  return true;
}

function escapeHtml(val: string): string {
  return val
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

function parseFormBody(req: IncomingMessage): Promise<Record<string, string>> {
  return new Promise((resolve) => {
    const chunks: Buffer[] = [];
    req.on('data', (chunk: Buffer) => chunks.push(chunk));
    req.on('end', () => {
      const raw = Buffer.concat(chunks).toString('utf8');
      const contentType = req.headers['content-type'] || '';
      const result: Record<string, string> = {};

      if (contentType.includes('multipart/form-data')) {
        const match = contentType.match(/boundary=([^;]+)/i);
        if (match) {
          const boundary = match[1].trim().replace(/^"|"$/g, '');
          const parts = raw.split(`--${boundary}`);
          for (const part of parts) {
            const nameMatch = part.match(/name="([^"]+)"/);
            const idx = part.indexOf('\r\n\r\n');
            if (nameMatch && idx !== -1) {
              const value = part.slice(idx + 4).replace(/\r\n$/, '');
              result[nameMatch[1]] = value;
            }
          }
        }
        resolve(result);
        return;
      }

      const params = new URLSearchParams(raw);
      params.forEach((v, k) => {
        result[k] = v;
      });
      resolve(result);
    });
  });
}

function saveFallbackEnquiry(data: Record<string, string>, sourcePage: string): void {
  try {
    const dir = path.join(ROOT_DIR, 'data');
    fs.mkdirSync(dir, {recursive: true});
    const file = path.join(dir, 'enquiries.json');
    let list: unknown[] = [];
    if (fs.existsSync(file)) {
      list = JSON.parse(fs.readFileSync(file, 'utf8'));
    }
    list.push({
      name: data.name,
      phone: data.phone,
      interest: data.interest || 'Buy a Property',
      message: data.message || '',
      source_page: sourcePage,
      created_at: new Date().toISOString(),
    });
    fs.writeFileSync(file, JSON.stringify(list, null, 2));
  } catch {
    // Non-fatal in read-only filesystems
  }
}

function handleFallbackProperties(urlObj: URL, res: ServerResponse): void {
  const basePath = path.join(PRERENDER_DIR, 'properties.html');
  const catalogPath = path.join(PRERENDER_DIR, 'catalog.json');
  const hasQuery =
    urlObj.searchParams.has('property_type') ||
    urlObj.searchParams.has('location') ||
    urlObj.searchParams.has('budget') ||
    urlObj.searchParams.has('bedrooms') ||
    urlObj.searchParams.has('area') ||
    urlObj.searchParams.has('sort') ||
    urlObj.searchParams.has('page');

  if (!hasQuery || !fs.existsSync(catalogPath) || !fs.existsSync(basePath)) {
    serveFile(res, basePath);
    return;
  }

  let html = fs.readFileSync(basePath, 'utf8');
  const catalog = JSON.parse(fs.readFileSync(catalogPath, 'utf8')) as {
    properties: Array<{
      title: string;
      slug: string;
      category: string;
      category_display: string;
      location: string;
      district: string;
      price_lakhs: number;
      price_display: string;
      area_sqft: number;
      area_display: string;
      bedrooms: number | null;
      main_image: string;
      is_demo: boolean;
    }>;
  };

  const types = urlObj.searchParams.getAll('property_type').filter(Boolean);
  const locs = urlObj.searchParams.getAll('location').filter((l) => l && l !== 'Madurai');
  const budget = (urlObj.searchParams.get('budget') || '').trim();
  const bedrooms = (urlObj.searchParams.get('bedrooms') || '').trim();
  const area = (urlObj.searchParams.get('area') || '').trim();
  const sort = (urlObj.searchParams.get('sort') || 'latest').trim();
  const page = Math.max(1, Number(urlObj.searchParams.get('page') || 1));

  let filtered = catalog.properties.filter((p) => {
    if (types.length && !types.includes(p.category)) return false;
    if (locs.length && !locs.some((l) => p.location.toLowerCase().includes(l.toLowerCase()))) return false;
    if (budget === 'below_25' && !(p.price_lakhs < 25)) return false;
    if (budget === '25_50' && !(p.price_lakhs >= 25 && p.price_lakhs <= 50)) return false;
    if (budget === '50_100' && !(p.price_lakhs > 50 && p.price_lakhs <= 100)) return false;
    if (budget === 'above_100' && !(p.price_lakhs > 100)) return false;
    if (bedrooms === '2' && p.bedrooms !== 2) return false;
    if (bedrooms === '3' && p.bedrooms !== 3) return false;
    if (bedrooms === '4' && !(p.bedrooms && p.bedrooms >= 4)) return false;
    if (area === 'under_1500' && !(p.area_sqft < 1500)) return false;
    if (area === '1500_2500' && !(p.area_sqft >= 1500 && p.area_sqft <= 2500)) return false;
    if (area === 'above_2500' && !(p.area_sqft > 2500)) return false;
    return true;
  });

  if (sort === 'price_asc') filtered = [...filtered].sort((a, b) => a.price_lakhs - b.price_lakhs);
  if (sort === 'price_desc') filtered = [...filtered].sort((a, b) => b.price_lakhs - a.price_lakhs);

  const perPage = 4;
  const totalPages = Math.max(1, Math.ceil(filtered.length / perPage));
  const safePage = Math.min(page, totalPages);
  const items = filtered.slice((safePage - 1) * perPage, safePage * perPage);

  const cardsHtml = items.length
    ? `<div class="properties-grid-2">${items
        .map(
          (p) => `
      <article class="property-card reveal is-revealed">
        <a href="/properties/${p.slug}/" class="property-card__media">
          <img src="/static/${p.main_image}" alt="${escapeHtml(p.title)}" />
          <span class="property-card__badge">${escapeHtml(p.category_display)}</span>
          ${p.is_demo ? '<span class="property-card__demo-tag">Demo Listing</span>' : ''}
        </a>
        <div class="property-card__body">
          <h3 class="property-card__title"><a href="/properties/${p.slug}/">${escapeHtml(p.title)}</a></h3>
          <div class="property-card__location"><span>${escapeHtml(p.location)}, ${escapeHtml(p.district)}</span></div>
          <div class="property-card__specs">
            ${p.bedrooms ? `<span class="property-card__spec-item"><span>${p.bedrooms} BHK</span></span>` : ''}
            <span class="property-card__spec-item"><span>${escapeHtml(p.area_display)}</span></span>
          </div>
          <div class="property-card__footer">
            <span class="property-card__price">${escapeHtml(p.price_display)}</span>
            <a href="/properties/${p.slug}/" class="circle-arrow-btn" aria-label="View details">&rarr;</a>
          </div>
        </div>
      </article>`
        )
        .join('')}</div>`
    : `<div class="detail-card" style="text-align:center;padding:48px 24px;">
         <h2 class="section-title" style="font-size:1.4rem;margin-bottom:10px;">No matching properties found</h2>
         <p style="color:var(--text-muted);margin-bottom:20px;">Try adjusting your selected filters or browse all Madurai listings.</p>
         <a href="/properties/" class="btn btn-primary">Reset Filters</a>
       </div>`;

  html = html.replace(
    /<span class="results-count">[^<]*<\/span>/,
    `<span class="results-count">${filtered.length} ${filtered.length === 1 ? 'Property' : 'Properties'} Found</span>`
  );
  html = html.replace(
    /<div class="properties-grid-2">[\s\S]*?(?=<\/div>\s*<\/div>\s*<\/div>\s*<\/section>)/,
    cardsHtml
  );

  res.writeHead(200, {'Content-Type': 'text/html; charset=utf-8'});
  res.end(html);
}

async function handleFallbackRequest(req: IncomingMessage, res: ServerResponse): Promise<void> {
  const urlObj = new URL(req.url || '/', `http://localhost:${PORT}`);
  const pathname = urlObj.pathname;

  if (pathname.startsWith('/static/')) {
    const rel = pathname.slice('/static/'.length).replace(/\.\./g, '');
    if (serveFile(res, path.join(ROOT_DIR, 'static', rel))) return;
    if (serveFile(res, path.join(ROOT_DIR, 'staticfiles', rel))) return;
  }

  if (req.method === 'POST') {
    const body = await parseFormBody(req);
    const name = (body.name || '').trim();
    const digits = (body.phone || '').replace(/\D/g, '');
    const honeypot = (body.website || '').trim();
    const isAjax = req.headers['x-requested-with'] === 'XMLHttpRequest';

    if (honeypot) {
      if (isAjax) {
        res.writeHead(400, {'Content-Type': 'application/json'});
        res.end(JSON.stringify({ok: false, errors: {website: ['Automated submission detected.']}}));
        return;
      }
      res.writeHead(302, {Location: '/contact/'});
      res.end();
      return;
    }

    if (name.length < 2 || digits.length < 10 || digits.length > 15) {
      const errors =
        name.length < 2
          ? {name: ['Please enter your full name (at least 2 characters).']}
          : {phone: ['Please enter a valid 10-digit phone or WhatsApp number.']};
      if (isAjax) {
        res.writeHead(400, {'Content-Type': 'application/json'});
        res.end(JSON.stringify({ok: false, errors}));
        return;
      }
      res.writeHead(302, {Location: pathname === '/contact/quick/' ? '/?enquiry=error#footer-enquiry' : pathname});
      res.end();
      return;
    }

    saveFallbackEnquiry(body, pathname);
    if (isAjax) {
      res.writeHead(200, {'Content-Type': 'application/json'});
      res.end(
        JSON.stringify({
          ok: true,
          message: 'Thank you! Your enquiry has been received. Our Madurai team will reach out shortly.',
        })
      );
      return;
    }

    if (pathname === '/contact/quick/') {
      res.writeHead(302, {Location: '/?enquiry=success#footer-enquiry'});
      res.end();
      return;
    }

    const htmlFile = pathname === '/contact/'
      ? path.join(PRERENDER_DIR, 'contact.html')
      : pathname.startsWith('/properties/')
        ? path.join(PRERENDER_DIR, `property_${pathname.replace(/^\/properties\/|\/$/g, '')}.html`)
        : path.join(PRERENDER_DIR, 'index.html');
    if (fs.existsSync(htmlFile)) {
      const html = fs.readFileSync(htmlFile, 'utf8').replace(
        '<div class="form-status-box"></div>',
        '<div class="form-status-box"><div class="alert alert-success">Thank you! Your enquiry has been received. Our Madurai team will contact you shortly.</div></div>'
      );
      res.writeHead(200, {'Content-Type': 'text/html; charset=utf-8'});
      res.end(html);
      return;
    }
  }

  if (pathname === '/' || pathname === '') {
    if (serveFile(res, path.join(PRERENDER_DIR, 'index.html'))) return;
  } else if (pathname === '/about' || pathname === '/about/') {
    if (serveFile(res, path.join(PRERENDER_DIR, 'about.html'))) return;
  } else if (pathname === '/properties' || pathname === '/properties/') {
    handleFallbackProperties(urlObj, res);
    return;
  } else if (pathname.startsWith('/properties/')) {
    const slug = pathname.replace(/^\/properties\/|\/$/g, '');
    if (serveFile(res, path.join(PRERENDER_DIR, `property_${slug}.html`))) return;
  } else if (pathname === '/projects' || pathname === '/projects/') {
    if (serveFile(res, path.join(PRERENDER_DIR, 'projects.html'))) return;
  } else if (pathname.startsWith('/projects/')) {
    const slug = pathname.replace(/^\/projects\/|\/$/g, '');
    if (serveFile(res, path.join(PRERENDER_DIR, `project_${slug}.html`))) return;
  } else if (pathname === '/contact' || pathname === '/contact/') {
    if (serveFile(res, path.join(PRERENDER_DIR, 'contact.html'))) return;
  }

  if (serveFile(res, path.join(ROOT_DIR, 'dist', 'index.html'))) return;
  res.writeHead(404, {'Content-Type': 'text/plain'});
  res.end('Not Found');
}

function proxyToDjango(req: IncomingMessage, res: ServerResponse): void {
  const headers: OutgoingHttpHeaders = {...req.headers};
  headers['host'] = req.headers.host || `${DJANGO_HOST}:${PORT}`;
  headers['x-forwarded-host'] = req.headers.host || `${DJANGO_HOST}:${PORT}`;
  headers['x-forwarded-proto'] = (req.headers['x-forwarded-proto'] as string) || 'http';

  const proxyReq = http.request(
    {
      hostname: DJANGO_HOST,
      port: DJANGO_PORT,
      path: req.url || '/',
      method: req.method,
      headers,
    },
    (proxyRes) => {
      res.writeHead(proxyRes.statusCode || 502, proxyRes.headers);
      proxyRes.pipe(res, {end: true});
    }
  );

  proxyReq.on('error', () => {
    handleFallbackRequest(req, res).catch(() => {
      if (!res.headersSent) {
        res.writeHead(500, {'Content-Type': 'text/plain'});
      }
      res.end('Internal Server Error');
    });
  });

  req.pipe(proxyReq, {end: true});
}

const server = http.createServer((req, res) => {
  if (djangoState === 'ready') {
    proxyToDjango(req, res);
    return;
  }
  handleFallbackRequest(req, res).catch(() => {
    if (!res.headersSent) {
      res.writeHead(500, {'Content-Type': 'text/plain'});
    }
    res.end('Internal Server Error');
  });
});

server.listen(PORT, '0.0.0.0', () => {
  console.log(`Valuable Properties listening on http://0.0.0.0:${PORT}`);
  startDjangoAsync();
});

const shutdown = () => {
  server.close();
  if (djangoProc && !djangoProc.killed) {
    djangoProc.kill('SIGTERM');
  }
  process.exit(0);
};

process.on('SIGINT', shutdown);
process.on('SIGTERM', shutdown);
