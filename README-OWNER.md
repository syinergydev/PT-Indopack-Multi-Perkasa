# PT Indopack Multi Perkasa — redesigned site (demo)

Static HTML/CSS/JS. Open index.html or serve the folder. Pages are generated from one data file (tools/build.py; run `python3 -I tools/build.py .` from the site root after editing it) — product list, contacts and WhatsApp text live there.

## Needs owner confirmation / files
1. **Catalog PDF missing — placeholder is live.** To activate: upload the PDF to the site root, then edit `assets/js/catalog-config.js` (set `file` to its exact name and `available: true`). Nothing else changes.
   (Original note:) **Catalog PDF missing** — it was not in the supplied ZIP. Put the original PDF, named exactly `IMP Product Catalouge.pdf`, in the site root; the Download buttons already point to it.
2. Sauce Container: no photo or info exists in the archive (page shows an inquiry message).
3. Paper Tray Medium: spec sheet `PTM.jpg` was a remote file not in the archive. Bento Tray: only a category photo, no spec sheet.
4. Paper Cup 9 oz: source reused the 7 oz photo as its second image; only the unique photo is shown.
5. Claims carried over from the old site, not verifiable here: "More than 20 kinds of product", SGS certification of paper/raw materials, "registered and certified by the government", warehouse description, "imported directly from China". No certificate documents were supplied; none are shown.
6. Old site claimed admin available 24/7 with a static "Online" image — removed (not a live status). Confirm if 24/7 should return.
7. Alfin's WhatsApp: source URL wa.me/6285749522732 used (the brief had 628574952732).
8. Product WhatsApp buttons go to the admin number (6287855351133) with a pre-filled Indonesian message naming the product. Change ADMIN_WA in build.py if you prefer a sales contact.
9. Wording of the "Commitment to Quality" sentence ("bring out the best of Indonesia") was garbled in the source — please confirm.
10. Hero used the building photo because the original hero image (IMP GROUP.jpg) is remote and absent.
