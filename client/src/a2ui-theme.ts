/**
 * Minimal theme for @a2ui/lit components
 *
 * The @a2ui/lit library requires a theme context for components to render
 * with proper colors and styling. Without it, components appear empty/invisible.
 */

import type { Types } from "@a2ui/lit/0.8";

const emptyElement: Record<string, boolean> = {};

/** Minimal theme matching the Theme type structure required by @a2ui/lit */
export const minimalTheme: Types.Theme = {
  components: {
    AudioPlayer: {},
    Button: {
      "layout-pt-2": true,
      "layout-pb-2": true,
      "layout-pl-3": true,
      "layout-pr-3": true,
      "border-br-12": true,
      "border-bw-0": true,
      "border-bs-s": true,
      "color-bgc-p40": true,
      "color-c-n100": true,
      "behavior-ho-80": true,
      "typography-w-500": true,
    },
    Card: {
      "border-br-9": true,
      "layout-p-4": true,
      "color-bgc-n100": true,
    },
    Column: { "layout-g-2": true },
    CheckBox: {
      container: {},
      element: {},
      label: {},
    },
    DateTimeInput: {
      container: {},
      element: {},
      label: {},
    },
    Divider: {},
    Icon: {},
    Image: {
      all: {},
      icon: {},
      avatar: {},
      smallFeature: {},
      mediumFeature: {},
      largeFeature: {},
      header: {},
    },
    List: { "layout-g-4": true, "layout-p-2": true },
    Modal: {
      backdrop: {},
      element: {},
    },
    MultipleChoice: {
      container: {},
      label: {},
      element: {},
    },
    Row: { "layout-g-4": true },
    Slider: {
      container: {},
      label: {},
      element: {},
    },
    Tabs: {
      container: {},
      element: {},
      controls: { all: {}, selected: {} },
    },
    Text: {
      all: { "layout-w-100": true, "layout-g-2": true },
      h1: { "typography-f-sf": true, "typography-w-400": true, "typography-sz-hs": true, "color-c-n10": true },
      h2: { "typography-f-sf": true, "typography-w-400": true, "typography-sz-tl": true, "color-c-n10": true },
      h3: { "typography-f-sf": true, "typography-w-400": true, "typography-sz-tl": true, "color-c-n10": true },
      h4: { "typography-f-sf": true, "typography-w-400": true, "typography-sz-bl": true, "color-c-n10": true },
      h5: { "typography-f-sf": true, "typography-w-400": true, "typography-sz-bm": true, "color-c-n10": true },
      caption: { "typography-sz-bm": true, "color-c-n30": true },
      body: { "typography-sz-bm": true, "color-c-n10": true },
    },
    TextField: {
      container: { "layout-w-100": true, "layout-g-2": true },
      label: { "color-c-p30": true },
      element: {
        "layout-pt-2": true,
        "layout-pb-2": true,
        "layout-pl-3": true,
        "layout-pr-3": true,
        "border-br-2": true,
        "border-bw-1": true,
        "color-bgc-n100": true,
        "color-bc-n70": true,
        "color-c-n10": true,
      },
    },
    Video: {},
  },
  elements: {
    a: emptyElement,
    audio: emptyElement,
    body: emptyElement,
    button: emptyElement,
    h1: emptyElement,
    h2: emptyElement,
    h3: emptyElement,
    h4: emptyElement,
    h5: emptyElement,
    iframe: emptyElement,
    input: emptyElement,
    p: emptyElement,
    pre: emptyElement,
    textarea: emptyElement,
    video: emptyElement,
  },
  additionalStyles: {},
  markdown: {
    p: [],
    h1: [],
    h2: [],
    h3: [],
    h4: [],
    h5: [],
    ul: [],
    ol: [],
    li: [],
    a: [],
    strong: [],
    em: [],
  },
};

/** CSS variables for A2UI color palette - neutral (n) and primary (p) */
export const a2uiColorVariables = `
  /* Neutral palette (grays) */
  --n-0: #000000;
  --n-5: #0d0d0d;
  --n-10: #1a1a1a;
  --n-15: #262626;
  --n-20: #333333;
  --n-25: #404040;
  --n-30: #4d4d4d;
  --n-35: #595959;
  --n-40: #666666;
  --n-50: #808080;
  --n-60: #999999;
  --n-70: #b3b3b3;
  --n-80: #cccccc;
  --n-90: #e6e6e6;
  --n-95: #f2f2f2;
  --n-98: #fafafa;
  --n-99: #fcfcfc;
  --n-100: #ffffff;

  /* Primary palette (purple - matches app) */
  --p-0: #1a0a2e;
  --p-5: #2d1542;
  --p-10: #3d1f5c;
  --p-15: #4d2976;
  --p-20: #5d3390;
  --p-25: #6d3daa;
  --p-30: #7d47c4;
  --p-35: #8d51de;
  --p-40: #667eea;
  --p-50: #818cf8;
  --p-60: #a5b4fc;
  --p-70: #c7d2fe;
  --p-80: #e0e7ff;
  --p-90: #eef2ff;
  --p-95: #f5f3ff;
  --p-98: #faf5ff;
  --p-99: #fdf4ff;
  --p-100: #ffffff;

  /* Secondary, tertiary, error - use primary as fallback */
  --s-40: #667eea;
  --s-60: #a5b4fc;
  --s-70: #c7d2fe;
  --t-40: #667eea;
  --t-60: #a5b4fc;
  --e-40: #ef4444;
  --e-80: #fca5a5;
  --e-95: #fef2f2;
  --nv-10: #1a1a1a;
  --nv-90: #e6e6e6;

  --color-scheme: light;
  --font-family: 'Inter', system-ui, -apple-system, sans-serif;
`;
