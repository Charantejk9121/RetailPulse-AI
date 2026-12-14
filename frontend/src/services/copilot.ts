
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

// Message types
export interface ChatMessage {
  role: "user" | "assistant";
  content: string;
}

// Conversation types
export interface Conversation {
  id: string;
  title: string;
  created_at: string;
  updated_at: string;
  message_count?: number;
}

// API response types
export interface CopilotResponse {
  success: boolean;
  question: string;
  answer: string;
  conversation_id: string;
}

export interface ConversationListResponse {
  success: boolean;
  total_conversations: number;
  data: Conversation[];
}

export interface ConversationDetailResponse {
  success: boolean;
  conversation: Conversation;
  messages: Array<{
    id: string;
    role: "user" | "assistant";
    content: string;
    created_at: string;
  }>;
}

// Common API error handler
async function handleResponse(response: Response) {
  if (!response.ok) {
    const error = await response.json().catch(() => null);
    throw new Error(
      error?.detail || "Something went wrong. Please try again."
    );
  }

  return response.json();
}

// Create a new conversation
export async function createConversation(): Promise<Conversation> {
  const response = await fetch(
    `${API_BASE_URL}/api/copilot/conversations`,
    { method: "POST" }
  );

  const result = await handleResponse(response);

  if (!result.success) {
    throw new Error("Unable to create conversation.");
  }

  return result.conversation;
}

// Get all conversations
export async function getConversations(): Promise<Conversation[]> {
  const response = await fetch(
    `${API_BASE_URL}/api/copilot/conversations`
  );

  const result: ConversationListResponse =
    await handleResponse(response);

  return result.data;
}

// Get one conversation with its messages
export async function getConversation(
  conversationId: string
): Promise<ConversationDetailResponse> {
  const response = await fetch(
    `${API_BASE_URL}/api/copilot/conversations/${conversationId}`
  );

  return handleResponse(response);
}

// Send a question to Gemini
export async function askCopilot(
  question: string,
  conversationId: string,
  history: ChatMessage[] = []
): Promise<CopilotResponse> {
  const response = await fetch(
    `${API_BASE_URL}/api/copilot/ask`,
    {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        question,
        conversation_id: conversationId,
        history,
      }),
    }
  );

  const result: CopilotResponse = await handleResponse(response);

  if (!result.success) {
    throw new Error("AI Copilot returned an unsuccessful response.");
  }

  return result;
}

// Delete a conversation
export async function deleteConversation(
  conversationId: string
): Promise<void> {
  const response = await fetch(
    `${API_BASE_URL}/api/copilot/conversations/${conversationId}`,
    { method: "DELETE" }
  );

  const result = await handleResponse(response);

  if (!result.success) {
    throw new Error("Unable to delete conversation.");
  }
}
