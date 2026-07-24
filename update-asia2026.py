#!/usr/bin/env python3
"""
Update asia2026 to photos.js v2 (HEIC + rich EXIF metadata).

Run from the root of your asia2026 clone:
    python3 /path/to/update-asia2026.py

Or pass the repo path explicitly:
    python3 /path/to/update-asia2026.py /path/to/asia2026
"""

import os, sys, glob, re

REPO = sys.argv[1] if len(sys.argv) > 1 else os.getcwd()

# ── 1. Update day pages ────────────────────────────────────────────────────────

day_files = sorted(glob.glob(os.path.join(REPO, "days", "*.html")))
print(f"Found {len(day_files)} day pages in {REPO}/days/")

for path in day_files:
    with open(path) as f:
        html = f.read()

    orig = html

    # Replace exif-js CDN with heic2any + exifr
    html = html.replace(
        '<script src="https://cdnjs.cloudflare.com/ajax/libs/exif-js/2.3.0/exif.min.js"></script>',
        '<script src="https://cdn.jsdelivr.net/npm/heic2any@0.0.4/dist/heic2any.min.js"></script>\n'
        '<script src="https://cdn.jsdelivr.net/npm/exifr@7/dist/lite.umd.js"></script>'
    )

    # Update file input accept attribute
    html = html.replace('accept="image/*" multiple', 'accept="image/*,.heic,.heif" multiple')
    html = html.replace("accept='image/*' multiple", "accept='image/*,.heic,.heif' multiple")

    # Add dayDate context to initUploadZone (only if not already present)
    html = html.replace(
        'TripPhotos.initUploadZone(zone, input, status);',
        'TripPhotos.initUploadZone(zone, input, status, { dayDate: dayDate });'
    )

    if html != orig:
        with open(path, "w") as f:
            f.write(html)
        print(f"  Updated {os.path.basename(path)}")
    else:
        print(f"  (no changes) {os.path.basename(path)}")

# ── 2. Update firebase-config.js ───────────────────────────────────────────────
# asia2026 uses the paris-london-2026 Firebase project but its own collection

cfg_path = os.path.join(REPO, "assets", "firebase-config.js")
with open(cfg_path) as f:
    cfg = f.read()

if "photoCollection" not in cfg:
    # Insert before the closing };
    cfg = re.sub(r"\n\};", ',\n  photoCollection: "asia_photos",\n  tripId: "asia-2026"\n};', cfg)
    with open(cfg_path, "w") as f:
        f.write(cfg)
    print(f"\nUpdated assets/firebase-config.js (added photoCollection + tripId)")
else:
    print(f"\nassets/firebase-config.js already has photoCollection — skipped")

# ── 3. Write photos.js v2 ──────────────────────────────────────────────────────

PHOTOS_JS = r"""/* ============================================================
   Trip Photos v2 — HEIC support, rich EXIF metadata, Firebase
   ============================================================
   Changes from v1:
   - Replaces exif-js with exifr (reads HEIC + JPEG EXIF natively)
   - Converts HEIC → JPEG via heic2any for cross-browser rendering
   - Stores rich metadata: GPS lat/lon, camera make/model, dimensions,
     file size, original MIME type, trip ID — ready for search/map features
   - COLLECTION and tripId read from window.firebaseConfig so this file
     is identical across all sites; only firebase-config.js differs
   ============================================================ */

(function (global) {
  var MAX_DIMENSION = 3200;
  var JPEG_QUALITY  = 0.82;

  var app, db, storage, initError = null;

  function getCollection() {
    return (window.firebaseConfig && window.firebaseConfig.photoCollection) || "photos";
  }

  function ensureInit() {
    if (app || initError) return;
    try {
      app     = firebase.initializeApp(window.firebaseConfig);
      db      = firebase.firestore();
      storage = firebase.storage();
    } catch (e) { initError = e; }
  }

  function pad(n) { return n < 10 ? "0" + n : "" + n; }

  function fallbackDateTime(file) {
    // Use UTC so dates are deterministic regardless of the uploader's timezone.
    var d = new Date(file.lastModified || Date.now());
    return {
      date:      d.getUTCFullYear() + "-" + pad(d.getUTCMonth() + 1) + "-" + pad(d.getUTCDate()),
      time:      pad(d.getUTCHours()) + ":" + pad(d.getUTCMinutes()) + ":" + pad(d.getUTCSeconds()),
      estimated: true
    };
  }

  function isHeic(file) {
    return /^image\/hei[cf]/i.test(file.type) ||
           /\.heic$/i.test(file.name) ||
           /\.heif$/i.test(file.name);
  }

  // Read rich EXIF using exifr — supports HEIC, JPEG, TIFF, PNG
  async function readExifData(file) {
    if (typeof exifr === "undefined") return null;
    try {
      return await exifr.parse(file, {
        pick: [
          "DateTimeOriginal", "CreateDate",
          "GPSLatitude", "GPSLongitude", "GPSLatitudeRef", "GPSLongitudeRef",
          "Make", "Model",
          "ExifImageWidth", "ExifImageHeight",
          "PixelXDimension", "PixelYDimension"
        ]
      }) || null;
    } catch (e) { return null; }
  }

  // Convert HEIC → JPEG for cross-browser rendering (Chrome, Firefox)
  async function convertHeicToJpeg(file) {
    if (typeof heic2any === "undefined") return file;
    try {
      var result = await heic2any({ blob: file, toType: "image/jpeg", quality: 0.92 });
      var blob   = Array.isArray(result) ? result[0] : result;
      var name   = file.name.replace(/\.heic$/i, ".jpg").replace(/\.heif$/i, ".jpg");
      return new File([blob], name, { type: "image/jpeg", lastModified: file.lastModified });
    } catch (e) { return file; }   // graceful fallback: return original
  }

  // Resize to MAX_DIMENSION, returns { blob, width, height }
  function resizeToBlob(file) {
    return new Promise(function (resolve, reject) {
      var img = new Image();
      var url = URL.createObjectURL(file);
      img.onload = function () {
        var w = img.width, h = img.height;
        if (w > MAX_DIMENSION || h > MAX_DIMENSION) {
          if (w > h) { h = Math.round(h * MAX_DIMENSION / w); w = MAX_DIMENSION; }
          else        { w = Math.round(w * MAX_DIMENSION / h); h = MAX_DIMENSION; }
        }
        var canvas = document.createElement("canvas");
        canvas.width = w; canvas.height = h;
        canvas.getContext("2d").drawImage(img, 0, 0, w, h);
        URL.revokeObjectURL(url);
        canvas.toBlob(function (blob) {
          if (blob) resolve({ blob: blob, width: w, height: h });
          else reject(new Error("toBlob failed"));
        }, "image/jpeg", JPEG_QUALITY);
      };
      img.onerror = function (e) { URL.revokeObjectURL(url); reject(e); };
      img.src = url;
    });
  }

  function sanitizeFilename(name) {
    return (name || "photo.jpg").replace(/[^a-zA-Z0-9._-]/g, "_");
  }

  function fmtTime(t) {
    if (!t) return "";
    var p = t.split(":"), h = parseInt(p[0], 10), m = p[1];
    var ampm = h >= 12 ? "PM" : "AM", h12 = h % 12 || 12;
    return h12 + ":" + m + " " + ampm;
  }

  // ── Main upload function ──────────────────────────────────────
  // context: optional { dayDate: "YYYY-MM-DD" } passed from the page
  async function addPhotoFile(file, context) {
    ensureInit();
    if (initError) throw initError;
    if (!/^image\//i.test(file.type) && !isHeic(file)) return null;

    // 1. Read EXIF from original file (exifr handles both HEIC and JPEG)
    var exif = await readExifData(file);

    // 2. Extract capture date/time
    var dt;
    if (exif) {
      var raw = exif.DateTimeOriginal || exif.CreateDate;
      if (raw instanceof Date && !isNaN(raw)) {
        dt = {
          date:      raw.getFullYear() + "-" + pad(raw.getMonth() + 1) + "-" + pad(raw.getDate()),
          time:      pad(raw.getHours()) + ":" + pad(raw.getMinutes()) + ":" + pad(raw.getSeconds()),
          estimated: false
        };
      }
    }
    if (!dt) dt = fallbackDateTime(file);

    // 3. Convert HEIC → JPEG if needed (so all browsers can render it)
    var uploadFile = isHeic(file) ? await convertHeicToJpeg(file) : file;

    // 4. Resize
    var resized;
    try { resized = await resizeToBlob(uploadFile); }
    catch (e) { return null; }

    // 5. Upload to Firebase Storage
    var col  = getCollection();
    var path = col + "/" + dt.date + "/" + Date.now() + "-" + sanitizeFilename(file.name.replace(/\.heic$/i, ".jpg"));
    var ref  = storage.ref().child(path);
    await ref.put(resized.blob, { contentType: "image/jpeg" });
    var url = await ref.getDownloadURL();

    // 6. Store rich metadata in Firestore
    var docData = {
      // Core (required for gallery queries)
      date:      dt.date,
      time:      dt.time,
      estimated: !!dt.estimated,
      filename:  file.name,
      url:       url,
      storagePath: path,
      addedAt:   firebase.firestore.FieldValue.serverTimestamp(),

      // Dimensions
      width:  resized.width,
      height: resized.height,

      // File info
      originalMime: file.type || (isHeic(file) ? "image/heic" : "image/jpeg"),
      fileSize:     file.size,

      // GPS (decimal degrees — null if not in EXIF)
      gpsLat: (exif && exif.latitude  != null) ? exif.latitude  : null,
      gpsLon: (exif && exif.longitude != null) ? exif.longitude : null,

      // Camera
      cameraMake:  (exif && exif.Make)  ? String(exif.Make).trim()  : null,
      cameraModel: (exif && exif.Model) ? String(exif.Model).trim() : null,

      // Trip context (enables cross-day search & map features)
      tripId:          (window.firebaseConfig && window.firebaseConfig.tripId) || null,
      uploadedFromDay: (context && context.dayDate) ? context.dayDate : dt.date
    };

    // Strip nulls to keep Firestore docs lean
    Object.keys(docData).forEach(function (k) { if (docData[k] === null) delete docData[k]; });

    var docRef = await db.collection(col).add(docData);
    docData.id = docRef.id;
    return docData;
  }

  async function deletePhoto(id, storagePath) {
    ensureInit();
    var col = getCollection();
    try { await db.collection(col).doc(id).delete(); } catch (e) {}
    if (storagePath) { try { await storage.ref().child(storagePath).delete(); } catch (e) {} }
  }

  function openLightbox(src, alt) {
    var overlay = document.createElement("div");
    overlay.className = "photo-lightbox";
    overlay.innerHTML = '<img src="' + src + '" alt="' + (alt || "").replace(/"/g, "&quot;") + '">';
    overlay.addEventListener("click", function () { overlay.remove(); });
    document.body.appendChild(overlay);
  }

  function renderGrid(containerEl, photos) {
    if (!photos.length) {
      containerEl.innerHTML = '<div class="photo-empty">No photos added for this day yet.</div>';
      return;
    }
    containerEl.innerHTML = "";
    var grid = document.createElement("div");
    grid.className = "photo-grid";
    photos.forEach(function (p) {
      var cell = document.createElement("div");
      cell.className = "photo-cell";
      var img = document.createElement("img");
      img.src = p.url; img.alt = p.filename || ""; img.loading = "lazy";
      img.addEventListener("click", function () { openLightbox(p.url, p.filename); });
      var cap = document.createElement("div");
      cap.className = "photo-cap";
      cap.innerHTML =
        '<span>' + fmtTime(p.time) +
        (p.estimated ? ' <em title="No camera date — estimated from file info">(est.)</em>' : '') +
        '</span>' +
        '<button type="button" class="photo-del" title="Remove photo">&times;</button>';
      cap.querySelector(".photo-del").addEventListener("click", async function () {
        await deletePhoto(p.id, p.storagePath);
      });
      cell.appendChild(img);
      cell.appendChild(cap);
      grid.appendChild(cell);
    });
    containerEl.appendChild(grid);
  }

  // Live Firestore listener — updates the gallery on all devices simultaneously
  function renderDayGallery(containerEl, dateStr) {
    ensureInit();
    if (initError) {
      containerEl.innerHTML = '<div class="photo-empty">Photos unavailable right now.</div>';
      return;
    }
    if (containerEl._unsub) { containerEl._unsub(); }
    containerEl.innerHTML = '<div class="photo-empty">Loading photos&hellip;</div>';
    var unsub = db.collection(getCollection()).where("date", "==", dateStr)
      .onSnapshot(function (snap) {
        var photos = [];
        snap.forEach(function (doc) { photos.push(Object.assign({ id: doc.id }, doc.data())); });
        photos.sort(function (a, b) { return (a.time || "").localeCompare(b.time || ""); });
        renderGrid(containerEl, photos);
      }, function () {
        containerEl.innerHTML = '<div class="photo-empty">Could not load photos.</div>';
      });
    containerEl._unsub = unsub;
  }

  // context: { dayDate: "YYYY-MM-DD" } — passed from each day page
  function initUploadZone(zoneEl, inputEl, statusEl, context) {
    ensureInit();
    function setStatus(msg) { if (statusEl) statusEl.textContent = msg; }

    async function handleFiles(fileList) {
      var files = Array.prototype.filter.call(fileList, function (f) {
        return /^image\//i.test(f.type) || isHeic(f);
      });
      if (!files.length) { setStatus("No image files found."); return; }
      setStatus("Uploading " + files.length + " photo" + (files.length > 1 ? "s" : "") + "…");
      var done = 0;
      for (var i = 0; i < files.length; i++) {
        try {
          var rec = await addPhotoFile(files[i], context);
          if (rec) { done++; setStatus(done + " of " + files.length + " uploaded…"); }
        } catch (e) { /* skip failed file */ }
      }
      setStatus(done + " of " + files.length + " photo" + (files.length > 1 ? "s" : "") + " uploaded.");
    }

    zoneEl.addEventListener("click", function () { inputEl.click(); });
    inputEl.addEventListener("change", function () {
      if (inputEl.files && inputEl.files.length) handleFiles(inputEl.files);
      inputEl.value = "";
    });
    ["dragenter", "dragover"].forEach(function (evt) {
      zoneEl.addEventListener(evt, function (e) {
        e.preventDefault(); e.stopPropagation(); zoneEl.classList.add("dragover");
      });
    });
    ["dragleave", "drop"].forEach(function (evt) {
      zoneEl.addEventListener(evt, function (e) {
        e.preventDefault(); e.stopPropagation(); zoneEl.classList.remove("dragover");
      });
    });
    zoneEl.addEventListener("drop", function (e) {
      if (e.dataTransfer && e.dataTransfer.files && e.dataTransfer.files.length) {
        handleFiles(e.dataTransfer.files);
      }
    });
  }

  global.TripPhotos = {
    addPhotoFile:     addPhotoFile,
    deletePhoto:      deletePhoto,
    renderDayGallery: renderDayGallery,
    initUploadZone:   initUploadZone,
    fmtTime:          fmtTime
  };
})(window);
"""

photos_path = os.path.join(REPO, "assets", "photos.js")
with open(photos_path, "w") as f:
    f.write(PHOTOS_JS)
print(f"Wrote assets/photos.js (v2)\n")

print("All done! Now run:")
print(f"  cd {REPO}")
print("  git add -A")
print('  git commit -m "Upgrade photos.js to v2: HEIC support + rich EXIF metadata"')
print("  git push")
