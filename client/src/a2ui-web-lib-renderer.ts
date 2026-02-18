/**
 * A2UI Renderer using @a2ui/lit web library
 *
 * This module renders A2UI JSON messages into UI using the official
 * @a2ui/lit package instead of hardcoded component functions.
 *
 * To use this in main.ts instead of the built-in renderA2UI:
 *
 *   1. Import: import { renderA2UIWithWebLib } from "./a2ui-web-lib-renderer.js";
 *   2. Replace: const a2uiEl = renderA2UI(response.a2ui);
 *      With:     const a2uiEl = renderA2UIWithWebLib(response.a2ui, (name, ctx) => {
 *                  handleUserMessage(`${name}: ${JSON.stringify(ctx)}`);
 *                });
 */

import { v0_8 } from "@a2ui/lit";
import "@a2ui/lit/ui";
import "./a2ui-theme-provider.js";

// ============================================================================
// Types (aligned with main.ts A2UI response format)
// ============================================================================

export interface A2UIMessage {
  beginRendering?: {
    surfaceId: string;
    root: string;
  };
  surfaceUpdate?: {
    surfaceId: string;
    components: A2UIComponent[];
  };
  dataModelUpdate?: {
    surfaceId: string;
    path: string;
    contents: Array<{
      key: string;
      valueString?: string;
      valueNumber?: number;
      valueBoolean?: boolean;
    }>;
  };
  deleteSurface?: {
    surfaceId: string;
  };
}

export interface A2UIComponent {
  id: string;
  component: Record<string, unknown>;
}

export type OnActionCallback = (actionName: string, context: Record<string, unknown>) => void;

// ============================================================================
// Renderer
// ============================================================================

/**
 * Render A2UI messages into HTML using the @a2ui/lit web library.
 *
 * @param messages - Array of A2UI protocol messages (beginRendering, surfaceUpdate, dataModelUpdate)
 * @param onAction - Callback when user triggers an action (e.g., button click)
 * @returns HTMLElement container with rendered surfaces
 */
export function renderA2UIWithWebLib(
  messages: A2UIMessage[],
  onAction: OnActionCallback
): HTMLElement {
  const container = document.createElement("div");
  container.className = "a2ui-surface a2ui-web-lib-renderer";

  // Theme provider - required for @a2ui/lit components to render with colors
  const themeProvider = document.createElement("a2ui-theme-provider");

  // Inject structural styles required by @a2ui/lit components
  const styleEl = document.createElement("style");
  styleEl.textContent = v0_8.Styles.structuralStyles;
  themeProvider.appendChild(styleEl);

  // Convert messages to ServerToClientMessage format expected by the processor
  const serverMessages = messages.map((msg) => {
    if (msg.beginRendering) {
      return { beginRendering: msg.beginRendering };
    }
    if (msg.surfaceUpdate) {
      return { surfaceUpdate: msg.surfaceUpdate };
    }
    if (msg.dataModelUpdate) {
      return { dataModelUpdate: msg.dataModelUpdate };
    }
    if (msg.deleteSurface) {
      return { deleteSurface: msg.deleteSurface };
    }
    return msg;
  }) as v0_8.Types.ServerToClientMessage[];

  // Create processor and process messages
  const processor = v0_8.Data.createSignalA2uiMessageProcessor();
  processor.clearSurfaces();
  processor.processMessages(serverMessages);

  // Get surfaces and render each one
  const surfaces = processor.getSurfaces();
  for (const [surfaceId, surface] of surfaces) {
    const surfaceEl = document.createElement("a2ui-surface") as HTMLElement & {
      surfaceId: string;
      surface: unknown;
      processor: typeof processor;
    };
    surfaceEl.surfaceId = surfaceId;
    surfaceEl.surface = surface;
    surfaceEl.processor = processor;

    surfaceEl.addEventListener("a2uiaction", ((evt: CustomEvent) => {
      const detail = evt.detail as {
        action: { name: string; context?: Array<{ key: string; value: Record<string, unknown> }> };
        dataContextPath?: string;
        sourceComponentId: string;
        sourceComponent: unknown;
      };

      const action = detail.action;
      const context: Record<string, unknown> = {};

      if (action.context) {
        for (const item of action.context) {
          const value = item.value;
          if (value && typeof value === "object") {
            if ("literalString" in value && value.literalString !== undefined) {
              context[item.key] = value.literalString;
            } else if ("literalNumber" in value && value.literalNumber !== undefined) {
              context[item.key] = value.literalNumber;
            } else if ("literalBoolean" in value && value.literalBoolean !== undefined) {
              context[item.key] = value.literalBoolean;
            } else if ("path" in value && value.path) {
              const path = processor.resolvePath(
                value.path as string,
                detail.dataContextPath
              );
              const data = processor.getData(
                detail.sourceComponent as v0_8.Types.AnyComponentNode,
                path,
                surfaceId
              );
              context[item.key] = data;
            }
          }
        }
      }

      onAction(action.name, context);
    }) as EventListener);

    themeProvider.appendChild(surfaceEl);
  }

  container.appendChild(themeProvider);
  return container;
}
