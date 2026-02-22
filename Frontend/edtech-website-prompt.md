# ASCEND EdTech — Premium Website Design Prompt
## Based on Lightweight.info Interaction & Animation Architecture

**Design Reference Video:** Lightweight.info scroll experience
**Industry:** EdTech / Online Education / Learning Platform

---

## 🎬 VIDEO INTERACTION BREAKDOWN (What to Replicate)

From the reference video, these are the **exact interaction patterns** to implement:

### 1. Hero Section — Text Reveal Animation
- Large bold white serif headline that **builds word-by-word** as the page loads
- Pattern observed: `"THE EVOLUTION OF"` → `"THE EVOLUTION OF PERFORMANCE"` (typewriter/stagger reveal)
- **EdTech equivalent:** `"THE EVOLUTION OF"` → `"THE EVOLUTION OF LEARNING"`
- "WELCOME" label appears in small caps above the headline first
- CTA button (`LEARN MORE`) fades in after headline completes
- Brand name appears in italic serif below the CTA (`Lightweight` → your brand name)

### 2. Left Sidebar — Scroll Progress Navigation
- Fixed vertical sidebar on the far left
- Shows numbered section labels: `01 PHILOSOPHY`, `02 CRAFT`, `03 INNOVATION`
- Active section indicator (small vertical line or dot)
- **EdTech equivalent:** `01 PHILOSOPHY`, `02 CURRICULUM`, `03 IMPACT`
- Acts as a live scroll depth tracker — sections highlight as user passes them

### 3. Hero Product Image — Dramatic Scroll Parallax
- The hero product image (bicycle wheel) starts **centered and relatively small** in the dark hero
- As the user **scrolls down**, the image **dramatically scales up** to fill the entire viewport
- Simultaneously, the background transitions from **deep black → light gray/white**
- The image "zooms in" through the screen as you scroll — giving a cinematic, immersive feel
- **EdTech equivalent:** Replace wheel with your own image (student, device, or abstract learning visual) using the same scroll-scale effect

### 4. Section Crosshair / Cursor Interaction
- A `+` crosshair cursor appears over the main content area
- Multiple `+` markers appear in the content zone as decorative measurement-grid elements
- Adds a technical/precision feel to the design

### 5. Text Animation On Scroll (Section Headlines)
- As you scroll into each section, the section headline **reveals character by character** or word by word
- Observed: `"PERFORMA"` → `"PERFORMANCE"` mid-scroll — letters appear as you scroll
- This creates a motion-linked text animation tied to scroll position (not just a CSS animation)

### 6. Dark-to-Light Transition
- Hero = near-pure black (`#0a0a0a`)
- After the full-bleed image zoom: page transitions to **light gray** (`#f0f0f0` or `#e8e8e8`)
- Subsequent sections alternate or hold on light
- Creates dramatic contrast and "emergence" feeling

---

## 📋 PROJECT OVERVIEW

Create a **premium, cinematic EdTech website** that conveys intellectual elevation and learning transformation. The design should feel bold, editorial, and performance-driven — using scroll-linked animation to create the feeling that knowledge itself is expanding as you move through the page.

**Key Goal:** Position your EdTech platform not as "just another course site" but as a **transformative learning experience** — like the difference between ordinary cycling and riding a Lightweight wheel.

### 🔍 Core Design Philosophy: The "Anti-Gravity Learning" Concept

Just as Lightweight's wheels defy gravity through precision engineering, your platform defies the weight of:
- Traditional, passive education
- Information overload without transformation
- Learning that feels heavy, slow, and ineffective

**Your EdTech "Anti-Gravity" Equivalents:**
- **Ideas that feel weightless yet powerful** — Your courses distill complex knowledge into clear, actionable insight
- **Precision curriculum over content bulk** — Quality over quantity; every lesson engineered for maximum understanding
- **The experience of ascension** — Students feel elevated, expanded, lifted to a new level of capability
- **Engineering excellence** — Your curriculum is hand-crafted with pedagogical precision, like aerospace-grade materials

---

## 🎨 VISUAL DESIGN & AESTHETIC

### Color Palette
- **Hero background:** Near-black (`#0a0a0a` or `#111111`)
- **Transition zone:** Deep charcoal (`#1a1a1a`) → mid-gray (`#888`) → light (`#f0f0f0`)
- **Light section background:** Soft warm white (`#f5f3f0` or `#ebebeb`)
- **Accent / CTA:** Vibrant contrast color — Electric Blue (`#0066FF`), Amber (`#F5A623`), or your brand color
- **Typography (dark sections):** White (`#ffffff`) and light gray (`#cccccc`)
- **Typography (light sections):** Dark charcoal (`#1a1a1a`) and medium gray (`#555555`)

### Typography
- **Hero headline:** Extra-bold serif — Playfair Display Bold, Canela, or GT Sectra — **48–80px**
- **Section headlines:** Same serif, slightly smaller — **36–52px**
- **Body text:** Clean sans-serif — Inter, Sohne, or DM Sans — **16–18px**, line-height 1.7
- **Nav / labels / tags:** Uppercase tracking — `letter-spacing: 0.15em` — **12–13px**
- **Italic brand accent:** Serif italic for brand name moments (like "Lightweight" italic in video)

### Visual Style
- **Cinematic, dark, editorial** — more Nolan film than colorful MOOC platform
- High-contrast imagery: students, screens, books, abstract knowledge visuals
- No flat icons or bubbly UI — everything should feel architectural and precise
- Photography style: dramatic lighting, single-subject focus, intentional negative space
- Use **your own image** as the hero product (replaces the bicycle wheel in parallax scroll)

---

## 🏗️ WEBSITE STRUCTURE & SECTIONS

### Main Navigation
```
Header Items (minimal, uppercase, spaced):
├── COURSES
├── CURRICULUM
├── ABOUT
├── COMMUNITY
├── BLOG
└── [Search icon]  +  [Enroll / Login button]
```
- Navigation is transparent on hero, becomes solid dark/light on scroll
- Logo: top-left in clean wordmark style

### Left Sidebar (Fixed, Scroll-Linked)
```
01  PHILOSOPHY
02  CURRICULUM  
03  IMPACT
```
- Thin vertical line beside active section
- Fades in after hero section begins scrolling
- Clicking a label smooth-scrolls to that section

---

## 🖥️ HOMEPAGE SECTIONS (Top to Bottom)

### Section 01 — HERO (Dark, Full Screen)

**Layout:**
- Full-viewport dark background (`#0a0a0a`)
- Centered text block (slightly left of center)
- Your product/hero image positioned right or center-bottom, partially cropped
- Left sidebar visible with `01 PHILOSOPHY` highlighted

**Content:**
```
[small caps, fade in first]
WELCOME

[staggered word-by-word reveal]
THE EVOLUTION OF
LEARNING

[fade in after headline]
[EXPLORE CURRICULUM]    ← CTA Button

[italic serif, small, below CTA]
YourBrandName
```

**Animation Sequence (on page load):**
1. `WELCOME` label fades in (0.3s delay)
2. `THE EVOLUTION OF` reveals word by word (0.6s–1.2s)
3. `LEARNING` lands with weight (1.4s)
4. CTA button fades up (1.8s)
5. Brand name appears in italic (2.1s)
6. Hero image fades/slides in from bottom (0.8s)

**Your Image Placement:**
- Use your own EdTech image (student at laptop, open book + light, abstract brain network, etc.)
- Position it like the bicycle wheel: centered/lower, partially visible, ready to scale up on scroll

---

### SCROLL TRANSITION — The Cinematic Moment

> **This is the most important interaction — replicate exactly from the video**

**How it works:**
- As user begins scrolling past the hero, the hero image **scales up dramatically** via `transform: scale()` tied to `window.scrollY`
- Background simultaneously transitions from black → light gray via background-color interpolation
- The text/CTA from hero fades out as scroll begins
- The image fills the full screen momentarily (like zooming into it)
- Then the image recedes to the left as the next section slides in from the right

**Implementation approach (GSAP + ScrollTrigger):**
```javascript
// Hero image scale on scroll
gsap.to(".hero-image", {
  scale: 3.5,
  opacity: 0,
  ease: "none",
  scrollTrigger: {
    trigger: ".hero",
    start: "top top",
    end: "bottom top",
    scrub: true
  }
});

// Background color transition
gsap.to(".hero", {
  backgroundColor: "#f0f0f0",
  ease: "none",
  scrollTrigger: {
    trigger: ".hero",
    start: "60% top",
    end: "bottom top",
    scrub: true
  }
});
```

---

### Section 02 — PHILOSOPHY (Light Background, Full Width)

**Layout:** Two-column — Image left (large), text right

**Content:**
```
[scroll-triggered character/word reveal]
ENGINEERED FOR
UNDERSTANDING

[body text]
Most education adds weight. We remove it.
Every course in our curriculum is built like precision 
engineering — complex ideas stripped to their essence, 
then delivered with the clarity that creates genuine mastery.

[link]
→ Our Philosophy
```

**Animation:** Headline reveals character-by-character as user scrolls into section (scroll-scrubbed, not time-based)

**Left sidebar:** `01 PHILOSOPHY` becomes active/highlighted

---

### Section 03 — CURRICULUM (Featured Courses Grid)

**Layout:** Full-width grid, 3–4 columns, dark cards on light background

**Section header:**
```
FEATURED CURRICULUM

See all courses →
```

**Each course card includes:**
- Course thumbnail (high contrast, dramatic)
- Course title (bold serif)
- Category tag (e.g., "DESIGN", "TECHNOLOGY", "LEADERSHIP")
- Duration + level indicator
- Hover state: subtle scale + gold/accent overlay

**Animation:** Cards stagger-fade in from bottom as section enters viewport

**Left sidebar:** Transitions to `02 CURRICULUM`

---

### Section 04 — CRAFT / HOW WE BUILD (Dark Section Return)

**Layout:** Back to dark background — full-width with large image and text overlay

**Content:**
```
[small label]
02  CRAFT

[large reveal headline]
HAND-ENGINEERED
INSIGHT

[body]
Like precision manufacturing that removes excess weight without 
sacrificing structural integrity, our curriculum design removes 
fluff without sacrificing depth. We distill what matters into 
what transforms.

[stat chips]
  2,400+ hours of content reviewed per course launch
  97% learner completion rate
  Built by practitioners, not professors
```

**Visual:** Your EdTech product image again — this time close-up detail, dramatic side lighting

---

### Section 05 — INNOVATION / IMPACT (Light Background)

**Layout:** Left image panel (40%), right text panel (60%)

**Content:**
```
[small label]
03  INNOVATION

[headline]
ASCENDING BEYOND
LIMITATION

[body]
The best learning doesn't feel heavy. It feels like levitation.
Our adaptive curriculum rises to meet you — precisely calibrated 
to your pace, your goals, your trajectory.

[CTA]
[BEGIN YOUR ASCENT]
```

**Animation:** Image panel slides in from left, text from right on scroll entry

---

### Section 06 — SOCIAL PROOF / COMMUNITY

**Layout:** Dark background — editorial grid of testimonials + social images

**Header:**
```
#LearnWithPurpose

Join thousands ascending toward mastery
```

**Grid items (3–4):**
- Student quote (1–2 sentences)
- Name + role/company
- Course taken
- Star rating or outcome metric

---

### Section 07 — STATS / IMPACT BAR

**Layout:** Full-width, alternating dark/light, single row of 4 metrics

```
12,000+        94%           48            #1
Learners     Completion    Courses     Rated Platform
Enrolled       Rate        Available    in EdTech 2025
```

**Animation:** Numbers count up when scrolled into view

---

### Section 08 — NEWSLETTER / ENROLL CTA

**Layout:** Full-screen dark section with large centered headline

```
STAY AHEAD.

Get curriculum drops, insights, and exclusive content
delivered directly to you.

[Email input field]    [SUBSCRIBE →]
```

---

### Footer

```
[Brand Logo]

COURSES    |    CURRICULUM    |    ABOUT    |    COMMUNITY    |    BLOG

© 2025 YourBrand. Engineered for Elevation.

[Social icons]    [Privacy]    [Terms]
```

---

## ⚙️ TECHNICAL IMPLEMENTATION

### Recommended Stack
- **Framework:** Next.js 14 (App Router)
- **Animation:** GSAP + ScrollTrigger (exact library used by Lightweight-style sites)
- **Styling:** Tailwind CSS + custom CSS for animation-specific classes
- **CMS:** Sanity or Contentful (for courses and blog)
- **Hosting:** Vercel
- **Video/media optimization:** next/image + Cloudinary

### Key Animation Libraries
```bash
npm install gsap
npm install @studio-freight/lenis  # Smooth scroll (replaces native scroll)
```

### Smooth Scroll Setup (Lenis — for the silky scroll feel in the video)
```javascript
import Lenis from '@studio-freight/lenis'

const lenis = new Lenis({
  duration: 1.2,
  easing: (t) => Math.min(1, 1.001 - Math.pow(2, -10 * t)),
  direction: 'vertical',
  smooth: true,
})

function raf(time) {
  lenis.raf(time)
  requestAnimationFrame(raf)
}
requestAnimationFrame(raf)
```

### Scroll-Linked Text Reveal (Character by Character)
```javascript
// Split text into spans, then reveal on scroll
import { SplitText } from "gsap/SplitText";

gsap.registerPlugin(SplitText, ScrollTrigger);

const split = new SplitText(".section-headline", { type: "chars,words" });

gsap.from(split.chars, {
  opacity: 0,
  y: 20,
  stagger: 0.03,
  scrollTrigger: {
    trigger: ".section-headline",
    start: "top 80%",
    end: "top 40%",
    scrub: 1
  }
});
```

### Left Sidebar Scroll Indicator
```javascript
// Highlight active section in sidebar
const sections = document.querySelectorAll('[data-section]');
const navItems = document.querySelectorAll('.sidebar-item');

sections.forEach((section, i) => {
  ScrollTrigger.create({
    trigger: section,
    start: "top center",
    end: "bottom center",
    onEnter: () => setActive(i),
    onEnterBack: () => setActive(i),
  });
});
```

### Performance
- All images in WebP format via next/image
- Lazy load everything below the fold
- Preload hero image and first above-fold font
- Use `will-change: transform` only on animated elements
- Target Lighthouse score: 90+ Performance

---

## 📝 CONTENT TONE & COPY

### Voice
- **Bold and direct** — no hedging, no filler
- **Aspirational but earned** — elevation through actual mastery, not hype
- **Technical precision with human warmth** — like a great professor who also ships code
- **Action-oriented** — every section moves toward the next step

### Anti-Gravity Copy Examples (EdTech Adaptation)

**Hero:**
> "THE EVOLUTION OF LEARNING"

**Philosophy Section:**
> "Most platforms add courses. We engineer ascent. Every lesson is precision-built to carry maximum insight with minimum friction — knowledge that feels weightless, lands with force."

**Craft Section:**
> "Like the rim-to-rim monocoque engineering that makes a 1,400g wheel outperform something twice its weight, our curriculum removes bulk without sacrificing depth. We've distilled what takes years to learn into what takes weeks to master."

**Innovation Section:**
> "The best learning doesn't feel heavy. It feels like levitation — the moment you understand something so completely it becomes effortless. That's the experience we engineer. Every time."

**Community Section:**
> "Join thousands of learners defying the gravity of stagnation. Together we're ascending — faster, lighter, further than we could alone."

---

## ✅ IMPLEMENTATION CHECKLIST

**Before Building:**
- [ ] Finalize your hero image (the "wheel equivalent" — your most iconic EdTech visual)
- [ ] Confirm brand color accent (will be used for CTA buttons only)
- [ ] Write all 8 section headlines and body copy
- [ ] Prepare course thumbnails in consistent aspect ratio (16:9)
- [ ] Set up GSAP license (Club GSAP needed for SplitText)
- [ ] Test Lenis smooth scroll across devices

**During Build:**
- [ ] Implement Lenis smooth scroll first (everything depends on this)
- [ ] Build hero section + scroll-scale image effect (highest priority)
- [ ] Add left sidebar with scroll-linked active states
- [ ] Implement character-reveal headlines per section
- [ ] Dark ↔ Light section transitions
- [ ] Course grid with hover states
- [ ] Stats counter animation
- [ ] Mobile responsiveness (sidebar collapses to progress dots on mobile)

**Before Launch:**
- [ ] Cross-browser test (Chrome, Safari, Firefox, Edge)
- [ ] Mobile performance test (GSAP animations can be heavy on older devices — add `prefers-reduced-motion` support)
- [ ] Lighthouse audit — target 90+ all categories
- [ ] SEO: meta tags, OG images, structured data for courses
- [ ] Analytics: scroll depth tracking to measure engagement with each section

---

## 📱 MOBILE ADAPTATION

The Lightweight-style experience is desktop-first. For mobile:
- Left sidebar → horizontal progress dots at bottom of screen
- Hero scroll-scale effect → simplified fade/zoom (less aggressive scale)
- Section transitions → vertical slide instead of parallax
- Character-by-character reveals → word-by-word (less granular, better performance)
- Grid sections → single column cards
- Keep hero headline bold and impactful — scale down to 36–44px

---

## 🎯 WHAT MAKES THIS EDTECH VERSION UNIQUE

| Lightweight.info (Original) | Your EdTech Site |
|---|---|
| Bicycle wheels as hero product | Your course/student imagery |
| "Evolution of Performance" | "Evolution of Learning" |
| WHEELS / HPC COCKPIT nav | COURSES / CURRICULUM nav |
| Aerospace engineering metaphor | Pedagogical engineering metaphor |
| PHILOSOPHY / CRAFT / INNOVATION | PHILOSOPHY / CURRICULUM / IMPACT |
| Carbon fiber close-ups | Course detail/student success visuals |
| Cycling community | Learning community |
| Premium wheel specs | Course outcomes + completion rates |

The **interaction language is identical** — the scroll-scale cinematic effect, the left sidebar, the character reveals, the dark-to-light transition — only the content domain changes from cycling performance to learning performance.

---

*This prompt is designed to give a developer or AI code generator everything needed to replicate the Lightweight.info scroll experience for an EdTech platform. Prioritize the scroll-scale hero transition above all else — it is the defining interaction of the entire experience.*
