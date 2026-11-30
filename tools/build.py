#!/usr/bin/env python3
"""Generates the static PT Indopack Multi Perkasa site from one data source.
Usage: python3 -I tools/build.py .  (run from the site root)
"""
import sys, html, urllib.parse, os

OUT = sys.argv[1]
SITE = "PT Indopack Multi Perkasa"

# ---------- verified contact data (taken from the original index.html) ----------
ADMIN_WA = "6287855351133"
CONTACTS = [
    dict(name="Alfin Supriadi", region="Surabaya–Sidoarjo", display="085749522732", wa="6285749522732"),
    dict(name="Bryan", region="Indonesia", display="08113434771", wa="628113434771"),
]
PHONE_DISPLAY = "+62 31 58259871"
PHONE_TEL = "+623158259871"
ADDRESS = "Pergudangan Safe N' Lock, Block K No. 1707-1708, Sidoarjo, Indonesia"
FACEBOOK = "https://www.facebook.com/indopackmp"
INSTAGRAM = "https://www.instagram.com/indopackmp"
CATALOG_PDF = "IMP%20Product%20Catalouge.pdf"  # original filename; file is NOT in the supplied ZIP (see assets/js/catalog-config.js)
BASE_URL = "https://syinergydev.github.io/PT-Indopack-Multi-Perkasa/"  # used only for absolute og:image; change if the domain changes

def wa(number, text):
    return "https://wa.me/%s?text=%s" % (number, urllib.parse.quote(text))

def wa_product(name):
    return wa(ADMIN_WA, "Halo PT Indopack Multi Perkasa, saya ingin menanyakan produk %s." % name)

WA_GENERAL = wa(ADMIN_WA, "Halo PT Indopack Multi Perkasa, saya ingin mendiskusikan kebutuhan kemasan saya.")

# ---------- catalog data ----------
P = "papercup/DSC0%s.jpg"
CATS = [
    dict(id="pc", file="details-pc.html", name="Paper Cup", img="pcp"),
    dict(id="ps", file="details-ps.html", name="Paper Soup", img="psp"),
    dict(id="pb", file="details-pb.html", name="Paper Bowl", img="pbp"),
    dict(id="lb", file="details-lb.html", name="Lunch Box", img="lbpt"),
    dict(id="pt", file="details-pt.html", name="Paper Tray", img="lbpt"),
    dict(id="bt", file="details-bt.html", name="Bento Tray", img="bt"),
    dict(id="sc", file="details-sc.html", name="Sauce Container", img=None),
]
CAT = {c["id"]: c for c in CATS}

def prod(pid, cat, name, photos, spec=None):
    return dict(id=pid, cat=cat, name=name, photos=photos, spec=spec)

PRODUCTS = [
    prod("pc-4oz", "pc", "Paper Cup 4 oz", ["papercup/DSC01941.jpg", "papercup/DSC01939.jpg"], "PAPERCUP/PC4.jpg"),
    prod("pc-7oz", "pc", "Paper Cup 7 oz", ["papercup/DSC01971.jpg", "papercup/DSC01972.jpg"], "PAPERCUP/PC7.jpg"),
    prod("pc-8oz", "pc", "Paper Cup 8 oz", ["papercup/DSC01976.jpg", "papercup/DSC01975.jpg"], "PAPERCUP/PC8.jpg"),
    # source reused DSC01972 (also the 7 oz photo) as 9 oz's second image; kept only the unique photo
    prod("pc-9oz", "pc", "Paper Cup 9 oz", ["papercup/DSC01974.jpg"], "PAPERCUP/PC9.jpg"),
    prod("pc-12oz", "pc", "Paper Cup 12 oz", ["papercup/DSC01981.jpg", "papercup/DSC01982.jpg"], "PAPERCUP/PC12.jpg"),
    prod("pc-16oz", "pc", "Paper Cup 16 oz", ["papercup/DSC01979.jpg", "papercup/DSC01980.jpg"], "PAPERCUP/PC16.jpg"),
    prod("ps-12oz", "ps", "Paper Soup 12 oz", ["pspb/DSC01985.jpg", "pspb/DSC01986.jpg"], "PAPERSOUP/PS12.jpg"),
    prod("ps-17oz", "ps", "Paper Soup 17 oz", ["pspb/DSC01987.jpg", "pspb/DSC01988.jpg"], "PAPERSOUP/PS17.jpg"),
    prod("pb-23oz", "pb", "Paper Bowl 23 oz", ["pspb/DSC01989.jpg", "pspb/DSC01990.jpg"], "PAPERBOWL/PB23.jpg"),
    prod("pb-28oz", "pb", "Paper Bowl 28 oz", ["pspb/DSC01991.jpg", "pspb/DSC01992.jpg"], "PAPERBOWL/PB28.jpg"),
    prod("lb-medium", "lb", "Lunch Box Medium", ["lbpt/DSC02108.jpg", "lbpt/DSC02109.jpg"], "LUNCHBOX/LBM.jpg"),
    prod("pt-medium", "pt", "Paper Tray Medium", ["lbpt/DSC01994.jpg"], None),
    prod("bt", "bt", "Bento Tray", ["bt.png"], None),
    prod("sc", "sc", "Sauce Container", [], None),
]

def opt(path):
    """path relative to assets/img -> optimized 720px jpg path (or None)"""
    base = path.rsplit(".", 1)[0]
    if "/" in base:
        key = base.replace("/", "__").lower()
    else:
        key = base.lower()
    return "assets/img/opt/%s-720.jpg" % key

def img_tag(path, alt, w, h, cls="", sizes="(min-width:900px) 33vw, 100vw", lazy=True, prio=False):
    o = opt(path)
    full = "assets/img/" + path
    attrs = 'src="%s" srcset="%s 720w, %s 1400w" sizes="%s"' % (o, o, full, sizes) if not path.endswith(".png") else 'src="%s"' % o
    return '<img %s alt="%s" width="%d" height="%d"%s%s>' % (
        attrs, html.escape(alt, quote=True), w, h,
        ' loading="lazy" decoding="async"' if lazy and not prio else (' fetchpriority="high"' if prio else ""),
        (' class="%s"' % cls) if cls else "")

ICON = dict(
    wa='<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12.04 2a9.9 9.9 0 0 0-8.5 14.9L2 22l5.25-1.38A9.9 9.9 0 1 0 12.04 2Zm0 18.1c-1.5 0-2.97-.4-4.25-1.17l-.3-.18-3.12.82.83-3.04-.2-.31a8.1 8.1 0 1 1 7.04 3.88Zm4.45-6.06c-.24-.12-1.44-.71-1.66-.79-.22-.08-.39-.12-.55.12s-.63.79-.77.95c-.14.16-.28.18-.52.06a6.6 6.6 0 0 1-3.28-2.87c-.25-.43.25-.4.73-1.34.08-.16.04-.3-.02-.42-.06-.12-.55-1.32-.75-1.8-.2-.47-.4-.4-.55-.41h-.47c-.16 0-.42.06-.64.3s-.84.82-.84 2c0 1.18.86 2.32.98 2.48.12.16 1.7 2.6 4.1 3.65 1.52.66 2.12.72 2.88.6.46-.07 1.44-.59 1.64-1.16.2-.57.2-1.05.14-1.16-.06-.1-.22-.16-.46-.28Z"/></svg>',
    dl='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3v12m0 0-4-4m4 4 4-4M4 20h16"/></svg>',
    check='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="m8 12.5 2.8 2.8L16 9.5"/></svg>',
    open='<svg class="icon-open" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg>',
    close='<svg class="icon-close" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18"/></svg>',
)

def e(s):
    return html.escape(s, quote=True)

# ---------- shared chunks ----------
def head(title, desc, rel=""):
    return """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>%s</title>
<meta name="description" content="%s">
<meta property="og:title" content="%s">
<meta property="og:description" content="%s">
<meta property="og:type" content="website">
<meta property="og:image" content="%sassets/img/gedungdepan.jpg">
<meta name="theme-color" content="#0e2a47">
<link rel="icon" href="assets/img/IMP.JPG">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&amp;display=swap" rel="stylesheet">
<link rel="stylesheet" href="assets/css/style.css">
</head>
""" % (e(title), e(desc), e(title), e(desc), BASE_URL)

def header(active):
    def a(href, label, key):
        cur = ""
        cls = ' class="is-active"' if active == key else ""
        return '<li><a href="%s"%s%s>%s</a></li>' % (href, cur, cls, label)
    return """<a class="skip-link" href="#main">Skip to content</a>
<header class="site-header">
  <div class="container">
    <a class="brand" href="index.html" aria-label="PT Indopack Multi Perkasa — home"><img src="assets/img/opt/imp-720.jpg" alt="" width="76" height="40"><span>PT Indopack Multi Perkasa</span></a>
    <button class="nav-toggle" type="button" aria-expanded="false" aria-controls="site-nav" aria-label="Open menu">%s%s</button>
    <nav id="site-nav" class="site-nav" aria-label="Main">
      <ul class="nav-list">
        %s
        %s
        %s
        %s
        %s
      </ul>
      <a class="btn btn--primary nav-cta-mobile" href="%s" target="_blank" rel="noopener">%s Discuss Your Packaging Needs</a>
    </nav>
    <a class="btn btn--primary btn--sm header-cta" href="%s" target="_blank" rel="noopener">%s Discuss Your Packaging Needs</a>
  </div>
</header>
""" % (ICON["open"], ICON["close"],
       a("index.html", "Home", "home"),
       a("index.html#about", "About", "about"),
       a("index.html#products", "Products", "products"),
       a("index.html#certification", "Certifications", "certification"),
       a("index.html#contact", "Contact", "contact"),
       WA_GENERAL, ICON["wa"], WA_GENERAL, ICON["wa"])

def footer():
    cat_links = "\n".join('<li><a href="%s">%s</a></li>' % (c["file"], c["name"]) for c in CATS)
    return """<footer class="site-footer">
  <div class="container">
    <div class="footer-grid">
      <div>
        <h3>PT Indopack Multi Perkasa</h3>
        <address>Pergudangan Safe N' Lock<br>Block K No. 1707-1708<br>Sidoarjo, Indonesia<br>Phone: <a href="tel:%s">%s</a></address>
      </div>
      <div><h3>Products</h3><ul>%s</ul></div>
      <div><h3>Company</h3><ul>
        <li><a href="index.html#about">About</a></li>
        <li><a href="index.html#certification">Certifications</a></li>
        <li><a href="index.html#catalog" data-catalog-footer>Company Catalog</a></li>
        <li><a href="index.html#contact">Contact</a></li></ul></div>
      <div><h3>Follow</h3><ul>
        <li><a href="%s" target="_blank" rel="noopener">Facebook</a></li>
        <li><a href="%s" target="_blank" rel="noopener">Instagram</a></li></ul></div>
    </div>
    <div class="footer-bottom"><span>&copy; PT Indopack Multi Perkasa. All rights reserved.</span><span>Website by SynergyDev</span></div>
  </div>
</footer>
<a class="wa-float" href="%s" target="_blank" rel="noopener" aria-label="Chat with us on WhatsApp">%s</a>
""" % (PHONE_TEL, PHONE_DISPLAY, cat_links, FACEBOOK, INSTAGRAM, WA_GENERAL, ICON["wa"])

GSAP_SCRIPTS = """<script src="https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.5/gsap.min.js" defer></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.5/ScrollTrigger.min.js" defer></script>
<script src="assets/js/catalog-config.js" defer></script>
<script src="assets/js/main.js" defer></script>
"""
# main.js is deferred and runs after gsap (defer keeps order). If the CDN is blocked, the site still works.

# ---------- home page ----------
def product_card(p):
    c = CAT[p["cat"]]
    detail = "%s#%s" % (c["file"], p["id"])
    if p["photos"]:
        thumb = '<a class="thumb" href="%s" tabindex="-1" aria-hidden="true">%s</a>' % (
            detail, img_tag(p["photos"][0], p["name"], 720, 480, sizes="(min-width:1100px) 25vw, (min-width:700px) 33vw, 100vw"))
    else:
        thumb = '<a class="thumb is-empty" href="%s" tabindex="-1" aria-hidden="true">Product photo available on request</a>' % detail
    return """<li class="product-card" data-cat="%s">
  %s
  <div class="body">
    <span class="cat">%s</span>
    <h3><a href="%s">%s</a></h3>
    <div class="actions">
      <a class="btn btn--outline btn--sm" href="%s">View Details</a>
      <a class="btn btn--wa btn--sm" href="%s" target="_blank" rel="noopener" aria-label="Ask about %s on WhatsApp">%s Inquire</a>
    </div>
  </div>
</li>""" % (p["cat"], thumb, e(c["name"]), detail, e(p["name"]), detail, wa_product(p["name"]), e(p["name"]), ICON["wa"])

def build_index():
    filters = '<button class="filter-btn" type="button" data-filter="all" aria-pressed="true">All Products</button>' + "".join(
        '<button class="filter-btn" type="button" data-filter="%s" aria-pressed="false">%s</button>' % (c["id"], c["name"]) for c in CATS)
    cards = "\n".join(product_card(p) for p in PRODUCTS)
    certs = [
        ("paper roll.png", "Paper Certification", "Our paper has been tested and certified by SGS in China, and is safe for use in food packaging.", 1200, 889),
        ("company.png", "Company Certification", "PT Indopack Multi Perkasa is registered and certified by the government.", 1200, 1200),
        ("warehouse.png", "Warehouse Standard", "Our warehouse uses stainless steel racks. Items are stacked on the racks and wrapped in plastic wrap to keep out dust and water.", 1200, 1078),
        ("committed.png", "Commitment to Quality", "We are committed to customer satisfaction and to providing consistently good products, and to bringing out the best of Indonesia.", 1200, 615),
    ]
    cert_html = "\n".join(
        '<li class="cert-item"><img src="assets/img/%s" alt="" width="%d" height="%d" loading="lazy"><h3>%s</h3><p>%s</p></li>' % (
            urllib.parse.quote(f), w, h, t, d) for f, t, d, w, h in certs)
    why = [
        ("recycle.png", "Recyclable", "Our products are mainly made from paper and plastic. Both are recyclable, and production creates no toxic waste."),
        ("qualityguarantee.png", "Best Quality", "We use high-quality paper and plastic materials, imported directly from China."),
        ("affordable.png", "Affordable", "Good quality at a price that works for your business."),
        ("various.png", "Various Products", "More than 20 kinds of products since we started, from paper cups and bowls to sauce containers."),
        ("customizable.png", "Customizable", "Branding matters in food and beverage. Our products can be printed with your logo."),
        ("foodgrade.png", "Safe for Food Use", "All our raw materials are certified by SGS, which means our products are safe for food use."),
    ]
    why_html = "\n".join(
        '<li class="why-item"><span class="icon"><img src="assets/img/whyusicon/%s" alt="" width="34" height="34" loading="lazy"></span><div><h3>%s</h3><p>%s</p></div></li>' % (f, t, d)
        for f, t, d in why)
    contacts = "\n".join("""<div class="contact-card">
      <span class="role">Marketing · %s</span>
      <h3>%s</h3>
      <p>%s</p>
      <a class="btn btn--wa btn--sm" href="https://wa.me/%s" target="_blank" rel="noopener">%s WhatsApp %s</a>
    </div>""" % (c["region"], c["name"], c["display"], c["wa"], ICON["wa"], c["name"].split()[0]) for c in CONTACTS)

    body = """<body data-page="home">
%s
<main id="main">
  <section class="hero" id="hero">
    <div class="container">
      <div>
        <h1>Food Packaging Solutions for Growing Businesses</h1>
        <p>Discover our range of paper-based food packaging products, developed to support food and beverage businesses.</p>
        <div class="hero-actions">
          <a class="btn btn--light" href="#products">Explore Our Products</a>
          <a class="btn btn--ghost-light" href="#contact">Contact Our Team</a>
        </div>
      </div>
      <div class="hero-media">
        <div class="photo"><img src="assets/img/opt/gedungdepan-720.jpg" srcset="assets/img/opt/gedungdepan-720.jpg 720w, assets/img/gedungdepan.jpg 1400w" sizes="(min-width:900px) 45vw, 100vw" alt="Front of the PT Indopack Multi Perkasa building" width="1400" height="819" fetchpriority="high"></div>
        <a class="product-chip" href="details-pc.html" aria-label="View Paper Cup products"><img src="assets/img/opt/pcp-720.jpg" alt="Paper cups in several sizes" width="720" height="720"><span>Paper Cup range</span></a>
      </div>
    </div>
  </section>

  <section class="section" id="about">
    <div class="container about-grid">
      <div class="about-media" data-img-reveal><img src="assets/img/opt/pcp-720.jpg" alt="Paper cups in several sizes" width="720" height="720" loading="lazy"><img src="assets/img/opt/pbp-720.jpg" alt="Paper bowls with lids" width="720" height="720" loading="lazy"></div>
      <div class="about-copy" data-reveal>
        <h2>About PT Indopack Multi Perkasa</h2>
        <p>We were founded in 2012 and began by producing our own paper cups and paper bowls, which became our signature products. We think through every detail to make the products our customers need.</p>
        <p>Two principles keep our production effective:</p>
        <ul class="about-points">
          <li>%s Maximum production</li>
          <li>%s Less production waste</li>
        </ul>
        <p>We keep developing new products to meet customers' needs. If quality and trust are your concern, they are our priority too.</p>
      </div>
    </div>
  </section>

  <section class="section section--soft" id="products">
    <div class="container">
      <div class="section-head" data-reveal>
        <h2>Our Products</h2>
        <p>Browse our paper and plastic food packaging by category. Open a product to see its photos and specification sheet, or ask us about it on WhatsApp.</p>
      </div>
      <div class="filters" data-filters role="group" aria-label="Filter products by category">%s</div>
      <p class="catalog-count" id="catalog-count" aria-live="polite"></p>
      <ul class="product-grid" id="product-grid" data-stagger>
%s
      </ul>
    </div>
  </section>

  <section class="download-band" id="catalog">
    <div class="container">
      <div data-reveal>
        <h2>Company Catalog</h2>
        <p data-catalog-text>Placeholder: the original company catalog PDF is being prepared and is not available to download yet. Message our team on WhatsApp and we will send you the current catalog.</p>
      </div>
      <div class="catalog-actions">
        <button class="btn btn--light" type="button" disabled data-catalog-btn>%s Download Company Catalog (PDF pending)</button>
        <a class="btn btn--ghost-light" href="%s" target="_blank" rel="noopener" data-catalog-fallback>%s Request the Catalog</a>
      </div>
    </div>
  </section>

  <section class="section" id="certification">
    <div class="container">
      <div class="section-head" data-reveal>
        <h2>Standards and Certification</h2>
        <p>From raw materials to our warehouse, we work to standards we can show you. Ask our team for supporting documents.</p>
      </div>
      <ul class="cert-grid" data-stagger>
%s
      </ul>
    </div>
  </section>

  <section class="section section--soft" id="why-us">
    <div class="container">
      <div class="section-head" data-reveal><h2>Why Choose Us</h2></div>
      <ul class="why-grid" data-stagger>
%s
      </ul>
    </div>
  </section>

  <section class="section" id="contact">
    <div class="container">
      <div class="section-head" data-reveal>
        <h2>Discuss Your Packaging Needs</h2>
        <p>Tell us what you are packaging and we will point you to the right products. Message our team directly on WhatsApp.</p>
      </div>
      <div class="contact-grid">
        <div data-reveal>
          <div class="contact-card">
            <h3>Office</h3>
            <address>%s</address>
            <p>Phone: <a class="tel" href="tel:%s">%s</a><br>WhatsApp admin: <a class="tel" href="%s" target="_blank" rel="noopener">%s</a></p>
            <a class="btn btn--wa btn--sm" href="%s" target="_blank" rel="noopener">%s Chat with Admin</a>
          </div>
          %s
          <div class="contact-card">
            <h3>Find us on social media</h3>
            <div class="social-row">
              <figure><a href="%s" target="_blank" rel="noopener"><img src="assets/img/qrinsta.jpeg" alt="QR code for our Instagram account" width="132" height="132" loading="lazy"></a><figcaption>Instagram</figcaption></figure>
              <figure><a href="%s" target="_blank" rel="noopener"><img src="assets/img/qrfb.jpeg" alt="QR code for our Facebook page" width="132" height="132" loading="lazy"></a><figcaption>Facebook</figcaption></figure>
            </div>
          </div>
        </div>
        <div class="contact-map" data-reveal>
          <iframe class="map-frame" title="Map of the PT Indopack Multi Perkasa office in Sidoarjo" src="https://www.google.com/maps/embed?pb=!1m18!1m12!1m3!1d3956.034401223687!2d112.744287514776!3d-7.461446194617381!2m3!1f0!2f0!3f0!3m2!1i1024!2i768!4f13.1!3m3!1m2!1s0x2dd7e7a3edbc9d09%%3A0xa8c127010acb20e7!2sPT.%%20Indopack%%20Multi%%20Perkasa!5e0!3m2!1sen!2sid!4v1678085730272!5m2!1sen!2sid" loading="lazy" referrerpolicy="no-referrer-when-downgrade" allowfullscreen></iframe>
        </div>
      </div>
    </div>
  </section>
</main>
%s
%s
</body>
</html>
""" % (header("home"), ICON["check"], ICON["check"], filters, cards, ICON["dl"], wa(ADMIN_WA, "Halo PT Indopack Multi Perkasa, saya ingin meminta katalog produk."), ICON["wa"], cert_html, why_html,
       e(ADDRESS), PHONE_TEL, PHONE_DISPLAY, "https://wa.me/" + ADMIN_WA, "0" + ADMIN_WA[2:], wa(ADMIN_WA, "Halo PT Indopack Multi Perkasa, saya ingin bertanya."), ICON["wa"],
       contacts, INSTAGRAM, FACEBOOK, footer(), GSAP_SCRIPTS)
    page = head("PT Indopack Multi Perkasa — Food Packaging Manufacturer, Sidoarjo",
                "Paper cups, paper soup cups, paper bowls, lunch boxes, paper trays, bento trays and sauce containers from PT Indopack Multi Perkasa, Sidoarjo, Indonesia.") + body
    open(os.path.join(OUT, "index.html"), "w").write(page)

# ---------- detail pages ----------
CAT_INTRO = {
    "pc": "Paper cups in %s. Cups can be printed with your logo — ask our team for details.",
    "ps": "Paper soup cups in %s.",
    "pb": "Paper bowls in %s.",
    "lb": "Paper lunch box in a medium size.",
    "pt": "Paper tray in a medium size.",
    "bt": "Bento tray for meals with separate compartments.",
    "sc": "Sauce containers for sauces and condiments.",
}

def sizes_phrase(items):
    names = [p["name"] for p in items]
    # "4, 7, 8, 9, 12 and 16 oz" for oz series, else names
    if all(n.endswith(" oz") for n in names):
        nums = [n.split()[-2] for n in names]
        s = ", ".join(nums[:-1]) + " and " + nums[-1] + " oz" if len(nums) > 1 else nums[0] + " oz"
        return ("%d sizes: %s" % (len(nums), s)) if len(nums) > 1 else "1 size: " + s
    return ", ".join(names)

def product_section(p, first):
    c = CAT[p["cat"]]
    if p["photos"]:
        main = p["photos"][0]
        o = opt(main)
        mimg = '<img src="%s" srcset="%s 720w, assets/img/%s 1400w" sizes="(min-width:900px) 40vw, 100vw" alt="%s" width="1400" height="933"%s>' % (
            o, o, main, e(p["name"]), "" if first else ' loading="lazy" decoding="async"') if not main.endswith(".png") else \
            '<img src="assets/img/%s" alt="%s" width="1200" height="1200">' % (main, e(p["name"]))
        thumbs = ""
        if len(p["photos"]) > 1:
            thumbs = '<div class="gallery-thumbs">' + "".join(
                '<button type="button" data-src="assets/img/%s" data-alt="%s — photo %d" aria-label="Show photo %d of %s"%s><img src="%s" alt="" width="76" height="56" loading="lazy"></button>' % (
                    ph, e(p["name"]), i + 1, i + 1, e(p["name"]), ' aria-current="true"' if i == 0 else ' aria-current="false"', opt(ph))
                for i, ph in enumerate(p["photos"])) + "</div>"
        gallery = '<div data-gallery><h3 class="block-title">Product photos</h3><div class="gallery-main">%s</div>%s</div>' % (mimg, thumbs)
    else:
        gallery = '<div><h3 class="block-title">Product photos</h3><div class="empty-hero">Product photo available on request</div></div>'
    if p["spec"]:
        spec = """<div class="spec-sheet"><h3 class="block-title">Specification sheet</h3>
          <button class="spec-thumb" type="button" data-lightbox="assets/img/detail-view/%s" data-alt="%s specification sheet"><img src="assets/img/detail-view/%s" alt="Specification sheet for %s" width="1360" height="810" loading="lazy"><span>Enlarge</span></button>
          <a class="text-link" href="assets/img/detail/%s" target="_blank" rel="noopener">Open original image</a></div>""" % (p["spec"], e(p["name"]), p["spec"], e(p["name"]), p["spec"])
    else:
        spec = '<div class="spec-sheet"><h3 class="block-title">Specification sheet</h3><p class="notice">Specifications for this product are not published online yet. Message our team and we will send you the details.</p></div>'
    return """<article class="product-detail" id="%s">
  <header class="product-head">
    <div>
      <p class="cat">%s</p>
      <h2>%s</h2>
    </div>
    <div class="inquiry-box">
      <a class="btn btn--wa" href="%s" target="_blank" rel="noopener">%s Inquire on WhatsApp</a>
      <a class="btn btn--outline" href="index.html#contact">Contact Our Team</a>
    </div>
  </header>
  <div class="grid">
    %s
    %s
  </div>
</article>""" % (p["id"], e(c["name"]), e(p["name"]), wa_product(p["name"]), ICON["wa"], gallery, spec)

def build_detail(c):
    items = [p for p in PRODUCTS if p["cat"] == c["id"]]
    intro_t = CAT_INTRO[c["id"]]
    intro = intro_t % sizes_phrase(items) if "%s" in intro_t else intro_t
    if c["id"] in ("bt", "sc"):
        intro += " Photos and specifications are available on request." if c["id"] == "sc" else " Specifications are available on request."
    cat_nav = "\n".join('<li><a href="%s"%s>%s</a></li>' % (x["file"], ' aria-current="page"' if x["id"] == c["id"] else "", x["name"]) for x in CATS)
    sections = "\n".join(product_section(p, i == 0) for i, p in enumerate(items))
    size_nav = ""
    if len(items) > 1 and all(p["name"].endswith(" oz") for p in items):
        size_nav = '<nav class="size-nav" aria-label="Sizes in %s"><span>Jump to size</span><ul>%s</ul></nav>' % (
            e(c["name"]), "".join('<li><a href="#%s">%s oz</a></li>' % (p["id"], p["name"].split()[-2]) for p in items))
    idx = [x["id"] for x in CATS].index(c["id"])
    prev_c, next_c = CATS[idx - 1] if idx > 0 else None, CATS[idx + 1] if idx < len(CATS) - 1 else None
    pager = '<nav class="pager" aria-label="Category navigation">%s%s</nav>' % (
        ('<a href="%s"><small>Previous category</small>%s</a>' % (prev_c["file"], e(prev_c["name"]))) if prev_c else "<span></span>",
        ('<a class="next" href="%s"><small>Next category</small>%s</a>' % (next_c["file"], e(next_c["name"]))) if next_c else "<span></span>")
    has_spec = any(p["spec"] for p in items)
    lightbox = """<dialog id="lightbox" class="lightbox" aria-label="Specification sheet"><div class="bar"><span data-title></span><button type="button" data-close>Close</button></div><img alt=""></dialog>""" if has_spec else ""
    desc = "%s from PT Indopack Multi Perkasa. %s" % (c["name"], intro)
    body = """<body data-page="product">
%s
<main id="main">
  <section class="page-head">
    <div class="container">
      <nav aria-label="Breadcrumb"><ol class="breadcrumb"><li><a href="index.html">Home</a></li><li><a href="index.html#products">Products</a></li><li aria-current="page">%s</li></ol></nav>
      <h1>%s</h1>
      <p>%s</p>
    </div>
  </section>
  <div class="container detail-layout">
    <nav class="cat-nav" aria-label="Product categories"><h2>Categories</h2><ul>
%s
    </ul></nav>
    <div class="detail-list">
%s
%s
%s
    </div>
  </div>
</main>
%s
%s
%s
</body>
</html>
""" % (header("products"), e(c["name"]), e(c["name"]), e(intro), cat_nav, size_nav, sections, pager, lightbox, footer(), GSAP_SCRIPTS)
    open(os.path.join(OUT, c["file"]), "w").write(head("%s — PT Indopack Multi Perkasa" % c["name"], desc) + body)

def build_legacy_redirect():
    # keeps old bookmarks working: details-lbpt.html was "Lunch Box & Paper Tray"
    open(os.path.join(OUT, "details-lbpt.html"), "w").write("""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>Lunch Box and Paper Tray — PT Indopack Multi Perkasa</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="refresh" content="0; url=details-lb.html"><link rel="canonical" href="details-lb.html"><meta name="robots" content="noindex"></head>
<body><p>This page has moved. Go to <a href="details-lb.html">Lunch Box</a> or <a href="details-pt.html">Paper Tray</a>.</p></body></html>
""")

build_index()
for c in CATS:
    build_detail(c)
build_legacy_redirect()
print("built", len(CATS) + 2, "pages")
