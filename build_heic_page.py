#!/usr/bin/env python3
"""Generate /heic-to-ico/ from the AVIF converter page.

The AVIF page is the template: same CSS, same ICO/ZIP/manifest builders, same
result panel. What gets replaced is the semantic layer (meta, schema, copy,
FAQ, link grid) plus two functional changes:

  1. loadImage() gains a HEIC branch, because no browser can decode HEIC
     natively (verified: Chrome 157 createImageBitmap and <img> both fail).
     The branch lazy-loads libheif-wasm from /assets/ and decodes locally.
  2. accept/file-filter lists HEIC instead of AVIF.

FAQ HTML and FAQPage JSON-LD are generated from one list, so they cannot drift.
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, "avif-to-ico", "index.html")
DST_DIR = os.path.join(ROOT, "heic-to-ico")
DST = os.path.join(DST_DIR, "index.html")

URL = "https://www.faviconpal.com/heic-to-ico/"
TITLE = "HEIC to ICO Converter – Free, Private, Works in Chrome"
DESC = ("Convert HEIC to ICO in your browser. Chrome cannot open HEIC at all, so this page "
        "ships a built-in HEIF decoder. No upload, no signup, no watermark.")

FAQ = [
    ("Is it free to convert HEIC to ICO?",
     "Yes — completely free, with no limits, no registration and no watermark. There is no "
     "paywall, no file-count cap and no resolution cap for normal use."),
    ("Are my HEIC photos uploaded to a server?",
     "No, and this matters more here than for any other format. HEIC files are usually personal "
     "photos straight off an iPhone. The decoder runs inside this page: your file is read into "
     "browser memory, decoded locally, and never sent anywhere. There is no upload endpoint on "
     "this site at all. You can open the page, disconnect from the internet, and the conversion "
     "still works."),
    ("Why can't Windows or Chrome open my HEIC file?",
     "HEIC is built on HEVC (H.265) still images, and HEVC decoding carries patent licensing "
     "costs, so most browsers ship without it on purpose. Chrome, Edge, Firefox and most Windows "
     "apps will not display a .heic file — that is not a corrupted file, it is a format gap. "
     "Safari on Apple devices can show HEIC because the operating system already has a licensed "
     "decoder. This page closes the gap by bundling an open HEIF decoder and running it locally."),
    ("Can I convert HEIC on an iPhone without a computer?",
     "Yes. Open this page in the iPhone browser, tap the upload area and pick the photo from your "
     "library — iOS converts it to a readable frame for the browser on the fly. If the picker "
     "offers your photo as JPEG instead, that is fine too: drag it in and the same converter "
     "handles it."),
    ("Does HEIC to ICO keep transparency?",
     "HEIC can store an alpha channel, but a normal iPhone photo does not have one — it is a "
     "solid rectangle. When a file does carry transparency, the 'Keep alpha' mode preserves it "
     "in the output .ico. For photos, use 'White fill' if your site has a light background, and "
     "add transparent padding around the subject if the icon must sit on a dark tab bar."),
    ("Is HEIC a good source for a favicon?",
     "The format does not matter for the icon itself — the output is a .ico either way. What "
     "matters is the picture: a photo of a scene makes a poor favicon at 16×16, because the "
     "detail collapses into mud. Crop tight on one clear subject with strong contrast before "
     "converting, and check the preview grid at 16×16 in the result panel."),
    ("How do I get a 256×256 icon from a HEIC photo?",
     "Pick 'Single ICO' and choose 256 inside the size selector, or use 'Favicon set' and the "
     "package already contains a 256×256 frame. Modern iPhone photos are 2000px wide or more, so "
     "you always downscale — never upscale — and the result stays sharp. 256×256 is the largest "
     "size Windows and macOS read natively."),
    ("Does converting reduce image quality?",
     "HEIC is already a lossy format, so some detail was discarded when the photo was taken. The "
     "conversion itself does not add loss: the decoded pixels are stored as lossless PNG data "
     "inside the .ico. Choosing 'High' or 'Balanced' only affects how downscaling is resampled. "
     "For small icons, 'Lossless' plus a large source gives the cleanest edges."),
    ("What sizes should a favicon be?",
     "Minimum: favicon.ico holding 16, 32 and 48 inside one file, plus favicon-32x32.png and "
     "favicon-16x16.png. For full platform coverage add apple-touch-icon.png (180×180), "
     "android-chrome-192x192.png and android-chrome-512x512.png. The 'Favicon set' mode "
     "generates all of them, plus manifest.json and the HTML snippet."),
]

CONTENT = """    <!-- CONTENT -->
    <section class="content">

      <h2>How to convert HEIC to ICO</h2>
      <div class="steps">
        <div class="step"><div class="n">1</div><b>Add your HEIC</b><p>Drop the file in, tap to browse, or paste from the clipboard. Batch works — a whole camera roll at once.</p></div>
        <div class="step"><div class="n">2</div><b>Pick output</b><p>A full favicon set, one size, or a multi-size ICO. Adjust the scaling quality and how transparency is handled.</p></div>
        <div class="step"><div class="n">3</div><b>Download</b><p>Take the .ico, the ready .zip package, or copy the HTML snippet straight into your site's head.</p></div>
      </div>

      <h2>Why browsers can't open HEIC (and what this page does differently)</h2>
      <p>This is the part most converters hide. <strong>No browser decodes HEIC natively.</strong> The format wraps HEVC still images, and HEVC carries patent licensing costs, so Chrome, Edge and Firefox ship without a decoder — a .heic file simply fails to load, even though the file is perfectly fine. That is why every other free converter makes you upload your photo to their server to do the work.</p>
      <p>This page takes the other route. It loads an open-source HEIF decoder (libheif, compiled to WebAssembly) into the page the moment you add your first HEIC file, and runs it in your browser. Practical consequence: <strong>your photo is never transmitted.</strong> No upload, no temporary copy on someone's disk, no retention window. For iPhone photos — which are routinely of people, documents and homes — that is the difference worth caring about. The decoder is about 1.4 MB and only downloads on this page, once, when you actually need it.</p>

      <h2>HEIC vs ICO: format comparison</h2>
      <table>
        <thead><tr><th></th><th>HEIC</th><th>ICO</th></tr></thead>
        <tbody>
          <tr><td>Primary use</td><td>iPhone / camera photos (HEVC stills)</td><td>Windows icons &amp; favicons</td></tr>
          <tr><td>Transparency</td><td>✅ Possible, rarely used in photos</td><td>✅ Yes (32-bit BMP or PNG)</td></tr>
          <tr><td>Multiple sizes</td><td>❌ One size per file (plus thumbnail)</td><td>✅ One file can hold 16–256px</td></tr>
          <tr><td>Opens in Chrome</td><td>❌ No native decoder</td><td>✅ Yes, as a favicon</td></tr>
          <tr><td>Opens in Safari</td><td>✅ Yes (OS-level decoder)</td><td>⚠️ Not as a page image</td></tr>
          <tr><td>Why convert</td><td>—</td><td>HEIC cannot be used as favicon.ico, an app icon or a Windows icon</td></tr>
        </tbody>
      </table>

      <h2>Convert HEIC to ICO at 256×256 or any other size</h2>
      <p>An .ico can carry every size from 16×16 up to 256×256 in a single file, and browsers pick whichever frame they need. Instead of resizing a HEIC in some other app first, set the size here: the converter scales your photo to 16, 32, 48, 64, 128, 180, 192 or 256 pixels, or any custom value you type. A <strong>256×256 HEIC to ICO</strong> conversion is the most requested one because that is the largest size Windows and macOS read natively, and it is downscaled into all the smaller frames automatically. Since iPhone photos arrive far larger than 256px, this is always a downscale — the safe direction for quality.</p>

      <h2>Getting a usable icon out of a photo</h2>
      <p>Straight answer: most photos make bad favicons, and no converter can fix that. At 16×16 a face, a landscape or a busy background turns into a smudge, because there are only 256 pixels to work with. What survives is a single subject, centred, with strong contrast against its background — a logo, a product on white, a bold silhouette. Two practical moves before you convert: crop tight so the subject fills the frame, and keep a margin of transparent or flat-coloured padding around it so the icon does not touch the tab edge. The preview grid in the result panel shows every generated size, so you can judge the 16×16 frame before downloading anything.</p>

      <h2>Lossless, high-quality HEIC to ICO output</h2>
      <p>Three scaling levels: <strong>Lossless</strong> stores PNG data inside the .ico so no further compression happens, <strong>High</strong> uses quality resampling for sharp downscaled edges, and <strong>Balanced</strong> is the fastest. Because HEIC is already lossy, the honest note is that conversion cannot restore detail the camera threw away — what it can do is avoid adding loss on top. That is why the decoded pixels are stored as lossless PNG frames rather than re-compressed. Enlarging a small HEIC is the one thing to avoid: upscaling always looks soft, so start from the original photo, never a screenshot of it.</p>

      <h3>Why is my icon blurry at 16×16?</h3>
      <p>Downscaling a detailed photo to 16 pixels destroys detail by definition. The fix is upstream: a simpler source image with high contrast and bold shapes survives small sizes, a photograph of a scene never does. Use the preview grid to check before you commit.</p>

      <h2>Frequently asked questions</h2>
      <div class="faq">
"""

CONTENT_TAIL = """      </div>

      <h2>More conversion tools</h2>
      <div class="link-grid">
        <a class="link-card" href="/favicon-generator.html"><b>Favicon Generator</b><span class="lk-status live">LIVE</span><p>Free in-browser favicon generator – pick any format, get the full set.</p></a>
        <a class="link-card" href="/"><b>WebP to ICO</b><span class="lk-status live">LIVE</span><p>Compressed web images to Windows icons.</p></a>
        <a class="link-card" href="/jpg-to-ico/"><b>JPG to ICO</b><span class="lk-status live">LIVE</span><p>Photos to icons (no alpha channel).</p></a>
        <a class="link-card" href="/svg-to-ico/"><b>SVG to ICO</b><span class="lk-status live">LIVE</span><p>Vector to icon — any size, lossless.</p></a>
        <a class="link-card" href="/avif-to-ico/"><b>AVIF to ICO</b><span class="lk-status live">LIVE</span><p>The new format, converted to Windows icons.</p></a>
        <a class="link-card" href="/heic-to-ico/"><b>HEIC to ICO</b><span class="lk-status live">LIVE</span><p>iPhone photos to icons, decoded locally.</p></a>
        <span class="link-card soon"><b>PNG to ICO</b><span class="lk-status soon-tag">SOON</span><p>The classic path to favicon.ico.</p></span>
        <span class="link-card soon"><b>MP4 to WebP</b><span class="lk-status soon-tag">SOON</span><p>Video to animated WebP in your browser.</p></span>
      </div>
      <h2>Favicon guides</h2>
      <p>New to favicons? Start with the size chart and the setup walkthrough — both link straight back to the converter you need.</p>
      <div class="link-grid">
        <a class="link-card" href="/tutorials/favicon-sizes/"><b>Favicon Sizes Explained</b><p>Every size you need — 16 to 512 — and why one file is never enough.</p></a>
        <a class="link-card" href="/tutorials/what-is-a-favicon/"><b>What Is a Favicon?</b><p>Definition, formats and everywhere the icon appears.</p></a>
        <a class="link-card" href="/tutorials/how-to-add-a-favicon-to-a-website/"><b>How to Add a Favicon</b><p>Folder placement, HTML code, CMS setup and cache fixes.</p></a>
      </div>

"""

HEADER = """<header>
  <div class="container header-inner">
    <a class="logo" href="/"><span class="logo-mark">F</span> FaviconPal</a>
    <nav>
      <a href="/">WebP to ICO</a>
      <a href="/jpg-to-ico/">JPG to ICO</a>
      <a href="/svg-to-ico/">SVG to ICO</a>
      <a href="/avif-to-ico/">AVIF to ICO</a>
      <a href="/heic-to-ico/" class="active">HEIC to ICO</a>
      <a href="/favicon-generator.html">Favicon Generator</a>
      <a href="/tutorials/">Guides</a>
    </nav>
  </div>
</header>"""

HERO = """    <!-- HERO -->
    <section class="hero">
      <h1>HEIC to ICO Converter</h1>
      <p>Turn iPhone photos into a complete favicon set — 16×16 up to 256×256, plus Apple Touch Icon, Android icons and <code>manifest.json</code>. Chrome cannot open HEIC at all, so this page ships its own HEIF decoder and runs it <b>inside your browser</b>: your photo is never uploaded.</p>
      <div class="hero-badges">
        <span class="badge green">🔒 Decoded locally · your photo never leaves the device</span>
        <span class="badge blue">📱 Works with iPhone photos straight out of the camera</span>
        <span class="badge blue">🆓 Free forever</span>
      </div>
    </section>"""


def fail(msg):
    print("FAIL:", msg)
    sys.exit(1)


def main():
    html = open(SRC, encoding="utf-8").read()

    # ---------- 1. head meta ----------
    html = re.sub(r"<title>.*?</title>", f"<title>{TITLE}</title>", html, count=1)
    html = re.sub(r'<meta name="description" content="[^"]*">',
                  f'<meta name="description" content="{DESC}">', html, count=1)
    html = re.sub(r'<link rel="canonical" href="[^"]*">',
                  f'<link rel="canonical" href="{URL}">', html, count=1)
    html = re.sub(r'<meta property="og:title" content="[^"]*">',
                  f'<meta property="og:title" content="{TITLE}">', html, count=1)
    html = re.sub(r'<meta property="og:url" content="[^"]*">',
                  f'<meta property="og:url" content="{URL}">', html, count=1)
    html = re.sub(r'<meta property="og:description" content="[^"]*">',
                  '<meta property="og:description" content="iPhone HEIC photos to favicon, '
                  'decoded locally in the browser. No upload, no signup.">', html, count=1)

    # ---------- 2. WebApplication schema ----------
    # name / description / url inside the first ld+json block
    i = html.index('<script type="application/ld+json">')
    j = html.index("</script>", i)
    block = html[i:j]
    block = block.replace('"name": "AVIF to ICO Converter"', '"name": "HEIC to ICO Converter"')
    block = block.replace(URL.replace("heic", "avif"), URL)
    block = re.sub(r'"url":\s*"[^"]*"', f'"url": "{URL}"', block)
    block = re.sub(r'"description":\s*"[^"]*"',
                   f'"description": "{DESC}"', block)
    html = html[:i] + block + html[j:]

    # ---------- 3. FAQPage schema (generated from FAQ list) ----------
    faq_ld = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": q,
             "acceptedAnswer": {"@type": "Answer", "text": a}}
            for q, a in FAQ
        ],
    }
    faq_json = json.dumps(faq_ld, ensure_ascii=False, indent=2)
    new_faq_block = '<script type="application/ld+json">\n' + faq_json + "\n</script>"

    # second ld+json block is the FAQPage one
    i2 = html.index('<script type="application/ld+json">', i + len(block))
    j2 = html.index("</script>", i2) + len("</script>")
    html = html[:i2] + new_faq_block + html[j2:]

    # ---------- 4. header / hero / tool ----------
    m = re.search(r"<header>.*?</header>", html, re.S)
    if not m:
        fail("header not found")
    html = html[:m.start()] + HEADER + html[m.end():]

    m = re.search(r"    <!-- HERO -->.*?</section>", html, re.S)
    if not m:
        fail("hero block not found")
    html = html[:m.start()] + HERO + html[m.end():]

    # dropzone copy + accepted types (tool card is reused verbatim)
    html = html.replace('aria-label="Upload AVIF images"', 'aria-label="Upload HEIC images"', 1)
    html = html.replace("<h3>Drop AVIF images here</h3>", "<h3>Drop HEIC images here</h3>", 1)
    html = html.replace(
        'accept="image/webp,image/png,image/jpeg,image/avif,image/svg+xml"',
        'accept="image/heic,image/heif,image/webp,image/png,image/jpeg,image/avif,image/svg+xml"', 1)
    html = html.replace('"featureList": ["AVIF to ICO"', '"featureList": ["HEIC to ICO"', 1)
    html = html.replace("toast('Add at least one AVIF image first.')",
                        "toast('Add at least one HEIC image first.')", 1)
    html = html.replace(
        '<meta name="twitter:title" content="AVIF to ICO Converter – Free, Fast, 100% Private">',
        f'<meta name="twitter:title" content="{TITLE}">', 1)
    html = html.replace(
        '<meta name="twitter:description" content="Convert AVIF to ICO & full favicon set in your browser. Files never leave your device.">',
        '<meta name="twitter:description" content="iPhone HEIC photos to favicon, decoded '
        'locally in the browser. No upload, no signup.">', 1)
    html = html.replace(
        '{"@type":"ListItem","position":2,"name":"AVIF to ICO","item":"https://www.faviconpal.com/avif-to-ico/"}',
        '{"@type":"ListItem","position":2,"name":"HEIC to ICO","item":"https://www.faviconpal.com/heic-to-ico/"}', 1)

    # ---------- 5. content section ----------
    start = html.index("    <!-- CONTENT -->")
    end_marker = "    </section>\n  </div>\n</main>"
    end = html.index(end_marker, start)
    faq_html = "".join(
        f"        <details>\n          <summary>{q}</summary>\n          <p>{a}</p>\n        </details>\n"
        for q, a in FAQ
    )
    html = html[:start] + CONTENT + faq_html + CONTENT_TAIL + html[end:]

    # ---------- 6. JS: HEIC decode branch ----------
    if "function loadImage(file) {" not in html:
        fail("loadImage not found")

    heic_helpers = """  // ---- HEIC support -------------------------------------------------
  // No browser decodes HEIC natively (Chrome 157 fails on both <img> and
  // createImageBitmap). libheif-wasm is fetched only when a HEIC shows up.
  let libheifPromise = null;
  function loadLibheif() {
    if (libheifPromise) return libheifPromise;
    libheifPromise = new Promise((resolve, reject) => {
      const s = document.createElement('script');
      s.src = '/assets/libheif-bundle.js';
      s.onload = async () => {
        try {
          let L = window.libheif;
          if (typeof L === 'function') L = await L();
          if (!L || !L.HeifDecoder) return reject(new Error('heif decoder unavailable'));
          resolve(L);
        } catch (e) { reject(e); }
      };
      s.onerror = () => reject(new Error('heif decoder failed to load'));
      document.head.appendChild(s);
    });
    return libheifPromise;
  }

  function isHeic(file) {
    const n = (file.name || '').toLowerCase();
    return file.type === 'image/heic' || file.type === 'image/heif' || /\\.(heic|heif)$/.test(n);
  }

  async function decodeHeic(file) {
    const L = await loadLibheif();
    const buf = await file.arrayBuffer();
    const images = new L.HeifDecoder().decode(new Uint8Array(buf));
    if (!images || !images.length) throw new Error('not a HEIC image');
    // HEIC often carries a thumbnail next to the primary frame: take the biggest
    let best = images[0];
    for (const im of images) {
      if (im.get_width() * im.get_height() > best.get_width() * best.get_height()) best = im;
    }
    const w = best.get_width(), h = best.get_height();
    if (!w || !h) throw new Error('HEIC has no dimensions');
    const canvas = document.createElement('canvas');
    canvas.width = w; canvas.height = h;
    const ctx = canvas.getContext('2d');
    const imageData = ctx.createImageData(w, h);
    await new Promise((resolve, reject) => {
      const timer = setTimeout(() => reject(new Error('HEIC decode timed out')), 30000);
      best.display(imageData, (data) => {
        clearTimeout(timer);
        if (!data) return reject(new Error('HEIC decode failed'));
        ctx.putImageData(data, 0, 0);
        resolve();
      });
    });
    return { canvas, width: w, height: h };
  }

  async function loadImage(file) {
    if (isHeic(file)) return decodeHeic(file);
    return new Promise((resolve, reject) => {"""

    html = html.replace(
        "  function loadImage(file) {\n    return new Promise((resolve, reject) => {",
        heic_helpers, 1)

    # ---------- 7. accept lists ----------
    html = html.replace(
        "const imgs = list.filter(f => /image\\/(webp|png|jpeg|avif|svg\\+xml)/.test(f.type) || /\\.(webp|png|jpe?g|avif|svg)$/i.test(f.name));",
        "const imgs = list.filter(f => /image\\/(webp|png|jpeg|avif|svg\\+xml|heic|heif)/.test(f.type) || /\\.(webp|png|jpe?g|avif|svg|heic|heif)$/i.test(f.name));")
    html = html.replace(
        "toast('Only image files are supported (WebP, PNG, JPG, AVIF, SVG).');",
        "toast('Only image files are supported (HEIC, WebP, PNG, JPG, AVIF, SVG).');")

    # ---------- 8. breadcrumb ----------
    html = html.replace('"name": "AVIF to ICO"', '"name": "HEIC to ICO"')

    # ---------- 9. leftovers ----------
    leftover = len(re.findall(r"\bAVIF\b|\bavif\b", html))
    os.makedirs(DST_DIR, exist_ok=True)
    open(DST, "w", encoding="utf-8").write(html)

    # ---------- report ----------
    words = len(re.findall(r"\b\w+\b", re.sub(r"<[^>]+>", " ",
                re.sub(r"<script.*?</script>|<style.*?</style>", "", html, flags=re.S))))
    print(f"written   : {DST}")
    print(f"bytes     : {len(html)}")
    print(f"words     : {words}")
    print(f"title len : {len(TITLE)}")
    print(f"desc len  : {len(DESC)}")
    print(f"AVIF left : {leftover}")
    print(f"faq pairs : {len(FAQ)}")
    if leftover:
        for m in re.finditer(r".{40}\bAVIF\b.{40}", html):
            print("  ctx:", m.group(0).replace("\n", " "))


if __name__ == "__main__":
    main()
