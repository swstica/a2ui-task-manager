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

import { renderA2UIWithWebLib } from "./a2ui-web-lib-renderer.js";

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

    // Render A2UI components using @a2ui/lit web library
    if (response.a2ui && response.a2ui.length > 0) {
      const a2uiEl = renderA2UIWithWebLib(response.a2ui, (actionName, context) => {
        handleUserMessage(`${actionName}: ${JSON.stringify(context)}`);
      });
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
