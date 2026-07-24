# Family Europe 2025 — Site Maintenance Guide

## Overview
GitHub Pages static site. Repo: https://github.com/Home-SF/familyeurope2025  
Trip: August 1–17, 2025 (17 days). 14 people.  
Route: SFO → Rome/Nice (pre-cruise) → Genoa → Monte Carlo (embarkation) → Livorno → Rome/Civitavecchia → Sorrento → Santorini → Rhodes → Antalya → Bodrum → Patmos → Athens → SFO  
Hotel Athens: King George — A Luxury Collection Hotel, Syntagma Square

## Key Files
| File | Contents |
|------|----------|
| `index.html` | Home page — route track, city sections, day-card grid |
| `assets/styles.css` | Shared styles (city colour variables, timeline, cards, photo gallery) |
| `assets/sunset.js` | Sunset time widget (reads data-lat/lon/tz/date from `.sunset-time` spans) |
| `assets/firebase-config.js` | Firebase project config (shared with parislondon2026) |
| `assets/photos.js` | Photo upload/gallery (`TripPhotos.initUploadZone`, `TripPhotos.renderDayGallery`) |
| `days/aug-01.html` … `days/aug-17.html` | Individual day pages |

---

## CSS Color Variables

```css
--rome:        #C8553D;   /* terracotta — pre-cruise Italy & Côte d'Azur (Days 1–4) */
--rome-soft:   #F7E1DC;
--cruise:      #1565A8;   /* deep Mediterranean blue — all cruise port days (Days 5–14) */
--cruise-soft: #D6E8F6;
--athens:      #3D5E9E;   /* Acropolis blue — Athens days (Days 15–16) */
--athens-soft: #DDE4F5;
--travel:      #B8842E;   /* amber — travel/embarkation/departure days */
--travel-soft: #F3E4C4;
```

Legacy aliases (`--paris`, `--london`, `--toronto`) are kept for JS compatibility with parislondon2026 shared scripts.

### Day hero class mapping
| Hero class | Used for |
|-----------|---------|
| `day-hero rome` | Days 1–4 (Rome, Nice, Genoa) |
| `day-hero travel` | Day 5 (Embarkation), Day 17 (Going Home) |
| `day-hero cruise` | Days 6–14 (all cruise port days + at sea) |
| `day-hero athens` | Days 15–16 (Athens) |

---

## Day Page Template

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>August N · Family Europe 2025</title>
<link rel="stylesheet" href="../assets/styles.css">
</head>
<body>
<nav class="topnav"><div class="wrap">
  <a class="brand" href="../index.html">Family <em>Europe</em> <em>2025</em></a>
  <div class="navlinks">
    <a href="../index.html#precruise">Pre-Cruise</a>
    <a href="../index.html#cruise">Cruise</a>
    <a href="../index.html#athens">Athens</a>
  </div>
</div></nav>

<header class="day-hero [CITY-CLASS]"><div class="wrap">
  <span class="tag [CITY]">Location</span>
  <div class="num">Day NN of 17 <span class="sunset-time" data-lat="LAT" data-lon="LON" data-tz="TZ" data-date="2025-08-NN"></span></div>
  <h1>August NN</h1>
  <p class="weekday">Weekday · Subtitle</p>
  <div class="hotel-line">Staying at <b>Hotel</b></div>
</div></header>

<div class="wrap">
  <div class="timeline"><h3>Today's plan</h3>
    <div class="event">
      <div class="etime">TIME</div>
      <div>
        <div class="etitle">TITLE</div>
        <div class="enote">NOTE</div>
        <div class="rlinks">
          <a href="https://www.google.com/maps/search/?api=1&query=..." target="_blank" rel="noopener" class="maps">Maps</a>
        </div>
        <div class="event-addr"><div>ADDRESS</div></div>
        <div class="event-map">
          <iframe src="https://maps.google.com/maps?q=...&output=embed" loading="lazy" title="MAP TITLE"></iframe>
          <div class="event-map-cap"><span>NAME</span><a href="https://www.google.com/maps/search/?api=1&query=...">Open in Maps →</a></div>
        </div>
      </div>
    </div>
  </div>

  <div class="photos-section">
    <h3>Photos from this day</h3>
    <div class="photo-dropzone" id="dropzone-aug-NN">
      <input type="file" id="fileinput-aug-NN" accept="image/*" multiple style="display:none">
      <span class="dz-label">Drop photos here or click to add</span>
    </div>
    <div class="photo-status" id="status-aug-NN"></div>
    <div class="photo-gallery" id="gallery-aug-NN"></div>
  </div>
</div>

<div class="wrap"><div class="pager">
  <a class="prev" href="aug-[PREV].html">August N-1</a>
  <a class="next" href="aug-[NEXT].html">August N+1</a>
</div></div>

<footer><div class="wrap">Family Europe 2025 · <a href="../index.html">Back to all days</a></div></footer>
<script src="../assets/sunset.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/exif-js/2.3.0/exif.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/firebase/12.15.0/firebase-app-compat.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/firebase/12.15.0/firebase-firestore-compat.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/firebase/12.15.0/firebase-storage-compat.min.js"></script>
<script src="../assets/firebase-config.js"></script>
<script src="../assets/photos.js"></script>
<script>
(function() {
  var dayDate = "2025-08-NN";
  var zone = document.getElementById("dropzone-aug-NN");
  var input = document.getElementById("fileinput-aug-NN");
  var status = document.getElementById("status-aug-NN");
  var gallery = document.getElementById("gallery-aug-NN");
  zone.addEventListener('click', function() { input.click(); });
  if (typeof TripPhotos !== 'undefined') {
    TripPhotos.initUploadZone(zone, input, status);
    TripPhotos.renderDayGallery(gallery, dayDate);
  }
})();
</script>
</body>
</html>
```

---

## Sunset Coordinates Per Day

| Day | Date | Location | lat | lon | tz |
|-----|------|----------|-----|-----|----|
| 01 | Aug 1 | SFO (travel) | 37.7749 | -122.4194 | America/Los_Angeles |
| 02 | Aug 2 | Rome | 41.9028 | 12.4964 | Europe/Rome |
| 03 | Aug 3 | Nice | 43.7102 | 7.2620 | Europe/Paris |
| 04 | Aug 4 | Nice/Genoa | 43.7102 | 7.2620 | Europe/Paris |
| 05 | Aug 5 | Monte Carlo | 43.7384 | 7.4246 | Europe/Monaco |
| 06 | Aug 6 | Livorno | 43.5485 | 10.3106 | Europe/Rome |
| 07 | Aug 7 | Rome/Civitavecchia | 41.9028 | 12.4964 | Europe/Rome |
| 08 | Aug 8 | Sorrento | 40.6263 | 14.3757 | Europe/Rome |
| 09 | Aug 9 | At Sea | 38.0 | 18.0 | Europe/Rome |
| 10 | Aug 10 | Santorini | 36.3932 | 25.4615 | Europe/Athens |
| 11 | Aug 11 | Rhodes | 36.4341 | 28.2176 | Europe/Athens |
| 12 | Aug 12 | Antalya | 36.8969 | 30.7133 | Europe/Istanbul |
| 13 | Aug 13 | Bodrum | 37.0344 | 27.4305 | Europe/Istanbul |
| 14 | Aug 14 | Patmos | 37.3201 | 26.5457 | Europe/Athens |
| 15 | Aug 15 | Athens | 37.9838 | 23.7275 | Europe/Athens |
| 16 | Aug 16 | Athens | 37.9838 | 23.7275 | Europe/Athens |
| 17 | Aug 17 | Athens Airport | 37.9364 | 23.9444 | Europe/Athens |

---

## Party Groups & Sizes

The 14 travellers split into sub-groups for some activities:

| Group | Members | Count |
|-------|---------|-------|
| SFO group | Mike, Uwen, Carl | 3 |
| Nice/KL group | Poh Thiam, Wee Kiat, Lyn, K. Oy | 4 |
| Toronto group | Michelle | 1 |
| Vancouver group | Norm, Amanda, Megan, Brodie | 4 |
| HK group | George, Mable | 2 |
| **Full group** | All 14 | **14** |

Use the correct party size in reservation notes and calendar events. Most port-day tours and dinners split into groups of 6–7 or use the full 14.

---

## rlinks Convention

**Order:** Website → Menu → Reserve → Maps → muted notes

```html
<div class="rlinks">
  <a href="URL" target="_blank" rel="noopener">Website</a>
  <a href="MENU_URL" target="_blank" rel="noopener">Menu</a>
  <a href="RESERVE_URL" target="_blank" rel="noopener">Reserve</a>
  <a href="https://www.google.com/maps/search/?api=1&query=..." target="_blank" rel="noopener" class="maps">Maps</a>
  <span class="rlink-muted">NOTE</span>
</div>
```

Only include links that exist. Maps link is always included for venues with a physical address.

---

## Photo Upload (Firebase)

Photos are stored in Firebase Storage keyed by `dayDate` (`"2025-08-NN"`). Each day page:
- Has a `#dropzone-aug-NN` click-to-upload zone
- Calls `TripPhotos.initUploadZone(zone, input, status)` on load
- Calls `TripPhotos.renderDayGallery(gallery, dayDate)` to display uploaded photos

Firebase config is shared with parislondon2026 (`assets/firebase-config.js`). Copy that file from the parislondon2026 repo if missing.

---

## Index Page Structure

`index.html` uses anchor IDs for nav links:
- `#precruise` — Pre-Cruise section (rome color, Days 1–4)
- `#cruise` — MSC Cruise section (cruise color, Days 6–14)
- `#athens` — Athens section (athens color, Days 15–16)

Day cards use `class="day-card [CITY]"` matching the hero color for that day.

---

## Commit & Push Workflow

Claude's bash sandbox cannot push to GitHub (no HTTPS auth). After making changes:

```bash
cd "/path/to/familyeurope2025"
git add -A
git commit -m "Description of changes"
git push origin main
```

The user runs `git push origin main` in Terminal. GitHub Pages redeploys automatically (usually under 1 minute).

---

## Standing Rules

### SCHEDULING & CALENDAR

**S1 — Google Calendar sync**  
Whenever an event is added to a day page, also add it as a Google Calendar event for **ceyuenlee@gmail.com** with the same name, time (local timezone for that port), location, duration, and notes.

**S2 — Chronological ordering**  
Always order timeline events on day pages chronologically. When inserting a new event, place it in time order, not at the end.

**S3 — Sunset time**  
Every day page must have a sunset widget. Use coordinates from the table above. The `.sunset-time` span is inside `.num` in the day hero.

**S4 — Public holiday annotation**  
If there is a public holiday at the day's location on that date, add a note at the top of the timeline section.

**S5 — WhatsApp update on new events**  
Each time a new event or reservation is added, produce a WhatsApp-style plain-text summary for copy-pasting: what was added, date/time, location, key details (party size, reservation reference, cost).

---

### MAPS & NAVIGATION

**M1 — Maps links on all venues**  
Every event with a physical address must have a Maps rlink. Use `https://www.google.com/maps/search/?api=1&query=URL-encoded-address`.

**M2 — Embedded map for key reservations**  
Major restaurant reservations and paid tours should include an embedded Google Maps iframe (`.event-map`) with a caption link. See day page template above.

---

### SITE FEATURES & CROSS-SITE RULES

**F1 — Mobile-first design**  
Test all pages at 375px width. Any new feature must work on small screens.

**F2 — Feature replication across all sites**  
When adding a non-location-specific feature (UI, functionality, layout) to any one site, replicate it across all other active trip sites built from this template (currently: parislondon2026, familyeurope2025). Do not wait to be asked.

**F3 — New site CLAUDE.md bootstrap**  
Each time a new trip site is created, copy the then-current CLAUDE.md as the starting point. Update only site-specific sections. All universal rules carry forward unchanged.

**F4 — Universal rules apply to all future sites**  
All rules not explicitly marked as site-specific apply to every future trip site using this template.

---

## Common Mistakes to Avoid

1. **Wrong hero class**: Match `.day-hero` class to the location (rome/cruise/athens/travel) — don't use the parislondon2026 paris/london/toronto classes.
2. **Pager links**: First day (`aug-01`) has no prev link; last day (`aug-17`) has no next link. Use `<span></span>` as placeholder.
3. **Photo IDs**: `dropzone-aug-NN`, `fileinput-aug-NN`, `status-aug-NN`, `gallery-aug-NN` — the `NN` must be zero-padded (01, 02 … 17) and match the `dayDate` string exactly.
4. **Missing JS assets**: `sunset.js`, `firebase-config.js`, `photos.js` must be present in `assets/`. Copy from parislondon2026 if missing.
5. **Timezone errors**: Antalya and Bodrum use `Europe/Istanbul` (UTC+3), not `Europe/Athens` (UTC+2).
6. **Party size**: Always check which sub-group an activity applies to before writing "N people". Full group = 14; individual activities may be 3, 4, 6, or 7.
