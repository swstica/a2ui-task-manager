/**
 * A2UI Task Manager - Main Entry Point
 *
 * This file demonstrates how to:
 * 1. Send messages to an A2UI-enabled agent
 * 2. Receive and render A2UI JSON responses
 * 3. Handle user interactions with rendered UI components
 */

// ============================================================================
// Types
// ============================================================================

interface A2UIResponse {
  text: string;
  a2ui: A2UIMessage[];
  surfaceId: string;
  error?: string;
}

interface A2UIMessage {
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
    contents: Array<{ key: string; valueString?: string; valueNumber?: number }>;
  };
  deleteSurface?: {
    surfaceId: string;
  };
}

interface A2UIComponent {
  id: string;
  component: Record<string, unknown>;
}

// ============================================================================
// State
// ============================================================================

let sessionId = `session_${Date.now()}`;
const dataModel: Record<string, unknown> = {};

// ============================================================================
// DOM Elements
// ============================================================================

const messagesContainer = document.getElementById("messages")!;
const userInput = document.getElementById("userInput") as HTMLInputElement;
const sendBtn = document.getElementById("sendBtn") as HTMLButtonElement;
const suggestions = document.querySelectorAll(".suggestion");

// ============================================================================
// API Client
// ============================================================================

/**
 * Send a message to the agent and get A2UI response
 */
async function sendMessage(message: string): Promise<A2UIResponse> {
  const response = await fetch("/api/query", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      message,
      session_id: sessionId,
    }),
  });

  if (!response.ok) {
    throw new Error(`API error: ${response.status}`);
  }

  return response.json();
}

// ============================================================================
// A2UI Renderer
// ============================================================================

/**
 * Render A2UI messages into HTML
 *
 * This is a simplified renderer that demonstrates the core concepts.
 * In production, you'd use the official @a2ui/web-lib package.
 */
function renderA2UI(messages: A2UIMessage[]): HTMLElement {
  const container = document.createElement("div");
  container.className = "a2ui-surface";

  // Build component map from all surfaceUpdate messages
  const componentMap = new Map<string, A2UIComponent>();
  let rootId = "";

  for (const msg of messages) {
    if (msg.beginRendering) {
      rootId = msg.beginRendering.root;
    }

    if (msg.surfaceUpdate) {
      for (const comp of msg.surfaceUpdate.components) {
        componentMap.set(comp.id, comp);
      }
    }

    if (msg.dataModelUpdate) {
      // Update the data model
      const path = msg.dataModelUpdate.path || "/";
      for (const content of msg.dataModelUpdate.contents) {
        const key = `${path}/${content.key}`.replace("//", "/");
        dataModel[key] = content.valueString ?? content.valueNumber;
      }
    }
  }

  // Render starting from the root component
  if (rootId && componentMap.has(rootId)) {
    const rendered = renderComponent(componentMap.get(rootId)!, componentMap);
    if (rendered) {
      container.appendChild(rendered);
    }
  }

  return container;
}

/**
 * Render a single A2UI component
 */
function renderComponent(
  comp: A2UIComponent,
  componentMap: Map<string, A2UIComponent>
): HTMLElement | null {
  const [type, props] = Object.entries(comp.component)[0];

  switch (type) {
    case "Text":
      return renderText(props as Record<string, unknown>);

    case "Button":
      return renderButton(props as Record<string, unknown>, componentMap);

    case "Card":
      return renderCard(props as Record<string, unknown>, componentMap);

    case "Column":
      return renderColumn(props as Record<string, unknown>, componentMap);

    case "Row":
      return renderRow(props as Record<string, unknown>, componentMap);

    case "Icon":
      return renderIcon(props as Record<string, unknown>);

    case "TextField":
      return renderTextField(props as Record<string, unknown>);

    case "MultipleChoice":
      return renderMultipleChoice(props as Record<string, unknown>);

    default:
      console.warn(`Unknown component type: ${type}`);
      return null;
  }
}

/**
 * Resolve a bound value (literal or data model path)
 */
function resolveValue(value: Record<string, unknown>): string {
  if (value.literalString !== undefined) {
    return value.literalString as string;
  }
  if (value.path) {
    return (dataModel[value.path as string] as string) || "";
  }
  return "";
}

// ============================================================================
// Component Renderers
// ============================================================================

function renderText(props: Record<string, unknown>): HTMLElement {
  const el = document.createElement("span");
  const text = props.text as Record<string, unknown>;
  el.textContent = resolveValue(text);

  const hint = props.usageHint as string;
  if (hint) {
    el.className = `a2ui-text-${hint}`;
  }

  return el;
}

function renderButton(
  props: Record<string, unknown>,
  componentMap: Map<string, A2UIComponent>
): HTMLElement {
  const btn = document.createElement("button");
  btn.className = "a2ui-button";

  // Render child (usually Text)
  const childId = props.child as string;
  if (childId && componentMap.has(childId)) {
    const child = renderComponent(componentMap.get(childId)!, componentMap);
    if (child) btn.appendChild(child);
  }

  // Handle action
  const action = props.action as Record<string, unknown>;
  if (action) {
    btn.onclick = () => handleAction(action);
  }

  return btn;
}

function renderCard(
  props: Record<string, unknown>,
  componentMap: Map<string, A2UIComponent>
): HTMLElement {
  const card = document.createElement("div");
  card.className = "a2ui-card";

  const childId = props.child as string;
  if (childId && componentMap.has(childId)) {
    const child = renderComponent(componentMap.get(childId)!, componentMap);
    if (child) card.appendChild(child);
  }

  return card;
}

function renderColumn(
  props: Record<string, unknown>,
  componentMap: Map<string, A2UIComponent>
): HTMLElement {
  const col = document.createElement("div");
  col.className = "a2ui-column";

  const children = props.children as Record<string, unknown>;
  const childIds = (children?.explicitList as string[]) || [];

  for (const childId of childIds) {
    if (componentMap.has(childId)) {
      const child = renderComponent(componentMap.get(childId)!, componentMap);
      if (child) col.appendChild(child);
    }
  }

  return col;
}

function renderRow(
  props: Record<string, unknown>,
  componentMap: Map<string, A2UIComponent>
): HTMLElement {
  const row = document.createElement("div");
  row.className = "a2ui-row";

  const children = props.children as Record<string, unknown>;
  const childIds = (children?.explicitList as string[]) || [];

  for (const childId of childIds) {
    if (componentMap.has(childId)) {
      const child = renderComponent(componentMap.get(childId)!, componentMap);
      if (child) row.appendChild(child);
    }
  }

  return row;
}

function renderIcon(props: Record<string, unknown>): HTMLElement {
  const span = document.createElement("span");
  span.className = "material-symbols-outlined a2ui-icon";

  const name = props.name as Record<string, unknown>;
  const iconName = resolveValue(name);

  // Map A2UI icon names to Material Symbols
  const iconMap: Record<string, string> = {
    check: "check_circle",
    delete: "delete",
    add: "add",
    folder: "folder",
    edit: "edit",
    star: "star",
  };

  span.textContent = iconMap[iconName] || iconName;
  return span;
}

function renderTextField(props: Record<string, unknown>): HTMLElement {
  const container = document.createElement("div");
  container.className = "a2ui-column";

  const label = props.label as Record<string, unknown>;
  if (label) {
    const labelEl = document.createElement("label");
    labelEl.textContent = resolveValue(label);
    labelEl.className = "a2ui-text-caption";
    container.appendChild(labelEl);
  }

  const input = document.createElement("input");
  input.type = "text";
  input.className = "a2ui-textfield";

  const text = props.text as Record<string, unknown>;
  if (text?.path) {
    input.value = (dataModel[text.path as string] as string) || "";
    input.onchange = () => {
      dataModel[text.path as string] = input.value;
    };
  }

  container.appendChild(input);
  return container;
}

function renderMultipleChoice(props: Record<string, unknown>): HTMLElement {
  const container = document.createElement("div");
  container.className = "a2ui-column";

  const options = props.options as Array<Record<string, unknown>>;
  const selections = props.selections as Record<string, unknown>;
  const selectionPath = selections?.path as string;

  for (const option of options || []) {
    const label = document.createElement("label");
    label.className = "a2ui-row";
    label.style.cursor = "pointer";

    const radio = document.createElement("input");
    radio.type = "radio";
    radio.name = selectionPath || "choice";
    radio.value = option.value as string;

    if (dataModel[selectionPath] === option.value) {
      radio.checked = true;
    }

    radio.onchange = () => {
      if (selectionPath) {
        dataModel[selectionPath] = option.value;
      }
    };

    const text = document.createElement("span");
    text.textContent = resolveValue(option.label as Record<string, unknown>);

    label.appendChild(radio);
    label.appendChild(text);
    container.appendChild(label);
  }

  return container;
}

// ============================================================================
// Action Handling
// ============================================================================

/**
 * Handle A2UI button actions
 */
function handleAction(action: Record<string, unknown>) {
  const name = action.name as string;
  const context = action.context as Array<Record<string, unknown>> || [];

  // Build context from data model
  const contextData: Record<string, unknown> = {};
  for (const item of context) {
    const key = item.key as string;
    const value = item.value as Record<string, unknown>;

    if (value.path) {
      contextData[key] = dataModel[value.path as string];
    } else if (value.literalString !== undefined) {
      contextData[key] = value.literalString;
    }
  }

  console.log(`Action: ${name}`, contextData);

  // Send action to agent as a follow-up message
  const message = `${name}: ${JSON.stringify(contextData)}`;
  handleUserMessage(message);
}

// ============================================================================
// UI Handlers
// ============================================================================

/**
 * Add a message to the chat
 */
function addMessage(content: string | HTMLElement, isUser: boolean) {
  // Remove welcome message if present
  const welcome = messagesContainer.querySelector(".welcome");
  if (welcome) welcome.remove();

  const messageDiv = document.createElement("div");
  messageDiv.className = `message ${isUser ? "user" : "assistant"}`;

  const bubble = document.createElement("div");
  bubble.className = "message-bubble";

  if (typeof content === "string") {
    bubble.textContent = content;
  } else {
    bubble.appendChild(content);
  }

  messageDiv.appendChild(bubble);
  messagesContainer.appendChild(messageDiv);
  messagesContainer.scrollTop = messagesContainer.scrollHeight;

  return bubble;
}

/**
 * Handle sending a user message
 */
async function handleUserMessage(message: string) {
  if (!message.trim()) return;

  // Clear input
  userInput.value = "";
  sendBtn.disabled = true;

  // Add user message
  addMessage(message, true);

  // Add loading indicator
  const loadingBubble = addMessage("Thinking", false);
  loadingBubble.classList.add("loading", "loading-dots");

  try {
    // Send to agent
    const response = await sendMessage(message);

    // Remove loading indicator
    loadingBubble.classList.remove("loading", "loading-dots");

    // Create response container
    const responseContainer = document.createElement("div");

    // Add text response
    if (response.text) {
      const textEl = document.createElement("p");
      textEl.textContent = response.text;
      responseContainer.appendChild(textEl);
    }

    // Render A2UI components
    if (response.a2ui && response.a2ui.length > 0) {
      const a2uiEl = renderA2UI(response.a2ui);
      responseContainer.appendChild(a2uiEl);
    }

    // Replace loading bubble content
    loadingBubble.innerHTML = "";
    loadingBubble.appendChild(responseContainer);
  } catch (error) {
    console.error("Error:", error);
    loadingBubble.classList.remove("loading", "loading-dots");
    loadingBubble.textContent = "Sorry, something went wrong. Please try again.";
  }

  sendBtn.disabled = false;
}

// ============================================================================
// Event Listeners
// ============================================================================

// Send button click
sendBtn.addEventListener("click", () => {
  handleUserMessage(userInput.value);
});

// Enter key in input
userInput.addEventListener("keypress", (e) => {
  if (e.key === "Enter") {
    handleUserMessage(userInput.value);
  }
});

// Suggestion chips
suggestions.forEach((chip) => {
  chip.addEventListener("click", () => {
    const prompt = chip.getAttribute("data-prompt");
    if (prompt) {
      handleUserMessage(prompt);
    }
  });
});

// ============================================================================
// Initialization
// ============================================================================

console.log("A2UI Task Manager initialized");
console.log("Session ID:", sessionId);
