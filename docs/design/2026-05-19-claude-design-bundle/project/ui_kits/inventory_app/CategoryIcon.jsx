/**
 * CategoryIcon — minimal SVG glyphs for each gear category.
 *
 * These are deliberate placeholders: confident geometry, single
 * stroke weight, currentColor so they tint with their container.
 * Designed for the search-tile pattern (need to be readable at
 * 32–48px in a busy gym).
 */

const ICONS = {
  // Weapons — horizontal blades, differentiated by guard shape
  "Florett": (
    <g>
      <line x1="3" y1="12" x2="18" y2="12" />
      <circle cx="20" cy="12" r="2.2" fill="currentColor" stroke="none" />
      <line x1="2" y1="9" x2="2" y2="15" />
    </g>
  ),
  "Degen": (
    <g>
      <line x1="3" y1="12" x2="18" y2="12" />
      <rect x="18" y="9" width="2" height="6" fill="currentColor" stroke="none" />
      <line x1="2" y1="8" x2="2" y2="16" />
    </g>
  ),
  "Säbel": (
    <g>
      <path d="M3 12 Q 12 8, 18 12" />
      <rect x="18" y="10" width="2" height="5" rx="1" fill="currentColor" stroke="none" />
      <line x1="2" y1="9" x2="2" y2="15" />
    </g>
  ),
  // Mask — rounded helmet silhouette
  "Maske": (
    <g>
      <path d="M5 7 Q 5 4, 8 4 H 16 Q 19 4, 19 7 V 14 Q 19 17, 16 18 H 12 Q 10 20, 9 20 V 18 Q 5 17, 5 14 Z" />
      <path d="M7 9 H 17 M7 12 H 17" strokeOpacity="0.5" />
    </g>
  ),
  // Jacket — wide shoulders, V-neck
  "Jacke": (
    <g>
      <path d="M5 6 L 9 5 L 12 8 L 15 5 L 19 6 L 20 11 L 17 11 L 17 19 L 7 19 L 7 11 L 4 11 Z" />
    </g>
  ),
  // Pants — two legs
  "Hose": (
    <g>
      <path d="M6 4 H 18 L 17 13 L 15 20 L 12 20 L 12 13 L 11 13 L 11 20 L 8 20 L 7 13 Z" />
    </g>
  ),
  // Glove — hand outline
  "Handschuh": (
    <g>
      <path d="M7 11 V 6 Q 7 4.5, 8.5 4.5 Q 10 4.5, 10 6 V 10 M 10 10 V 5 Q 10 3.5, 11.5 3.5 Q 13 3.5, 13 5 V 10 M 13 10 V 5.5 Q 13 4, 14.5 4 Q 16 4, 16 5.5 V 11 M 16 11 V 8 Q 16 6.5, 17.5 6.5 Q 19 6.5, 19 8 V 14 Q 19 19, 13 20 Q 7 19, 7 14 Z" />
    </g>
  ),
  // Plastron — chest pad, asymmetric
  "Plastron": (
    <g>
      <path d="M7 5 L 17 5 L 19 11 L 17 19 L 7 19 L 5 11 Z" />
      <path d="M7 11 H 17" strokeOpacity="0.4" />
    </g>
  ),
};

window.CategoryIcon = function CategoryIcon({ category, size = 24, className }) {
  const glyph = ICONS[category] ?? (
    <g><circle cx="12" cy="12" r="8" /></g>
  );
  return (
    <svg
      className={className}
      width={size}
      height={size}
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.75"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
    >
      {glyph}
    </svg>
  );
};
