/**
 * Theme provider for @a2ui/lit components
 *
 * Wraps A2UI surfaces and provides the theme context required for
 * components to render with proper colors and styling.
 */

import { LitElement, html, css, unsafeCSS } from "lit";
import { customElement, property } from "lit/decorators.js";
import { provide } from "@lit/context";
import * as UI from "@a2ui/lit/ui";
import { minimalTheme, a2uiColorVariables } from "./a2ui-theme.js";

@customElement("a2ui-theme-provider")
export class A2UIThemeProvider extends LitElement {
  @property({ type: Object, attribute: false })
  @provide({ context: UI.Context.themeContext })
  theme = minimalTheme;

  static styles = [
    css`
      :host {
        display: block;
      }
    `,
    unsafeCSS(`:host { ${a2uiColorVariables} }`),
  ];

  render() {
    return html`<slot></slot>`;
  }
}
