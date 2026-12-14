# Accessibility checklist per area

| Area | Key checks |
| --- | --- |
| Images / non-text content | Informative images have meaningful alt text; decorative images and icons are hidden from assistive tech; icon-only controls have an accessible name |
| Frames | Embedded frames have a relevant title |
| Color and contrast | Text/background contrast ≥ 4.5:1 (3:1 for large text, UI components and state indicators); no information carried by color alone (status, required, error) |
| Time-based media | Captions and transcripts for audio and video (often N/A) |
| Tables | Data tables have a caption or accessible name and correct header associations; layout is not built from tables |
| Links | Link purpose understandable from its text or context (no bare "click here"); links are visually identifiable |
| Dynamic behavior / scripts | Widgets (modals, menus, tabs, accordions, selects) are keyboard-operable and expose correct roles and states; dynamic changes are announced (live regions, status messages); no keyboard trap; focus moves to and returns from dialogs |
| Required elements | Page language declared, meaningful page title updated on navigation, DOM order coherent independently of CSS |
| Structure | Heading hierarchy without skips, semantic lists, landmarks (`nav`, `main`…) |
| Presentation | Usable with CSS disabled, at 200% text zoom and 320px reflow; no text in images; visible focus indicator on every interactive element; target size ≥ 24×24 CSS px |
| Forms | Every field has a programmatic label targeting the interactive element itself (not a wrapper); related fields grouped (`fieldset`/`legend`); errors announced and associated to the field; required fields flagged by more than color; help for redundant entry and accessible authentication |
| Navigation | Several ways to reach a page or function; skip links work; focus order is logical and focus is not obscured; consistent navigation and help |
| Consultation | No imposed time limit without a way to extend; nothing flashes more than 3 times per second; no complex gesture without a simple alternative; motion honors `prefers-reduced-motion` |
