
import { useEffect, useRef, useState } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import {
  Bot,
  User,
  Send,
  Sparkles,
  Plus,
  LoaderCircle,
  MessageSquare,
  Trash2,
  Clock,
  PanelLeft,
} from "lucide-react";

import {
  askCopilot,
  createConversation,
  getConversations,
  getConversation,
  deleteConversation,
  type ChatMessage,
  type Conversation,
} from "../services/copilot";

interface Message {
  role: "user" | "assistant";
  content: string;
}

const WELCOME_MESSAGE: Message = {
  role: "assistant",
  content:
    "Hello! I'm your RetailPulse AI Copilot. I can analyze your historical sales, customer segments, demand forecasts and inventory intelligence. What would you like to know?",
};

const suggestions = [
  "What is my total historical revenue?",
  "Which customer segment contributes the most revenue?",
  "Which forecasting model performed best?",
  "Which products have high stockout risk?",
];

export default function AICopilot() {
  const [messages, setMessages] = useState<Message[]>([
    WELCOME_MESSAGE,
  ]);
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [activeConversationId, setActiveConversationId] = useState<string | null>(null);
  const [question, setQuestion] = useState("");
  const [loading, setLoading] = useState(false);
  const [historyLoading, setHistoryLoading] = useState(true);
  const [error, setError] = useState("");
  const [sidebarOpen, setSidebarOpen] = useState(true);

  const bottomRef = useRef<HTMLDivElement>(null);

  async function loadConversationList() {
    try {
      const data = await getConversations();
      setConversations(data);
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Unable to load conversation history."
      );
    } finally {
      setHistoryLoading(false);
    }
  }

  useEffect(() => {
    loadConversationList();
  }, []);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({
      behavior: "smooth",
    });
  }, [messages, loading]);

  function handleNewChat() {
    if (loading) return;
    setActiveConversationId(null);
    setMessages([WELCOME_MESSAGE]);
    setQuestion("");
    setError("");
  }

  async function handleSelectConversation(conversationId: string) {
    if (loading || historyLoading) return;

    setError("");
    setHistoryLoading(true);

    try {
      const result = await getConversation(conversationId);
      setActiveConversationId(result.conversation.id);
      setMessages(
        result.messages.map((message) => ({
          role: message.role,
          content: message.content,
        }))
      );
      setQuestion("");
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Unable to load this conversation."
      );
    } finally {
      setHistoryLoading(false);
    }
  }

  async function handleDeleteConversation(
    conversationId: string,
    event: React.MouseEvent<HTMLButtonElement>
  ) {
    event.stopPropagation();

    if (loading) return;

    const confirmed = window.confirm(
      "Are you sure you want to delete this conversation? This cannot be undone."
    );

    if (!confirmed) return;

    setError("");

    try {
      await deleteConversation(conversationId);

      setConversations((previous) =>
        previous.filter((conversation) => conversation.id !== conversationId)
      );

      if (activeConversationId === conversationId) {
        setActiveConversationId(null);
        setMessages([WELCOME_MESSAGE]);
        setQuestion("");
      }
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Unable to delete conversation."
      );
    }
  }

  async function handleSend(customQuestion?: string) {
    const userQuestion = (
      customQuestion ?? question
    ).trim();

    if (!userQuestion || loading || historyLoading) return;

    setQuestion("");
    setError("");
    setLoading(true);

    const conversationHistory: ChatMessage[] = messages
      .filter((message) => message !== WELCOME_MESSAGE)
      .slice(-20)
      .map((message) => ({
        role: message.role,
        content: message.content,
      }));

    setMessages((previous) => [
      ...previous,
      { role: "user", content: userQuestion },
    ]);

    try {
      let conversationId = activeConversationId;

      if (!conversationId) {
        const newConversation = await createConversation();
        conversationId = newConversation.id;
        setActiveConversationId(conversationId);
      }

      const result = await askCopilot(
        userQuestion,
        conversationId,
        conversationHistory
      );

      setMessages((previous) => [
        ...previous,
        { role: "assistant", content: result.answer },
      ]);

      await loadConversationList();
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Something went wrong. Please try again."
      );
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="flex h-[calc(100vh-110px)] min-h-[600px] overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-sm">

      {/* Sidebar */}
      <aside
        className={`${
          sidebarOpen ? "flex w-72" : "hidden"
        } shrink-0 flex-col border-r border-slate-200 bg-white`}
      >
        <div className="border-b border-slate-200 p-4">
          <button
            onClick={handleNewChat}
            disabled={loading}
            className="flex w-full items-center justify-center gap-2 rounded-xl bg-indigo-600 px-4 py-3 text-sm font-semibold text-white transition hover:bg-indigo-700 disabled:opacity-50"
          >
            <Plus size={18} />
            New Chat
          </button>
        </div>

        <div className="flex items-center gap-2 px-4 py-4 text-xs font-semibold uppercase tracking-wider text-slate-400">
          <Clock size={14} />
          Recent Conversations
        </div>

        <div className="flex-1 space-y-1 overflow-y-auto px-2 pb-3">
          {historyLoading && conversations.length === 0 ? (
            <div className="flex items-center justify-center gap-2 py-8 text-xs text-slate-400">
              <LoaderCircle size={15} className="animate-spin" />
              Loading history...
            </div>
          ) : conversations.length === 0 ? (
            <p className="px-3 py-6 text-center text-xs text-slate-400">
              No previous conversations yet.
            </p>
          ) : (
            conversations.map((conversation) => (
              <div
                key={conversation.id}
                onClick={() => handleSelectConversation(conversation.id)}
                className={`group flex cursor-pointer items-center gap-2 rounded-lg px-3 py-3 transition ${
                  activeConversationId === conversation.id
                    ? "bg-indigo-50 text-indigo-700"
                    : "text-slate-600 hover:bg-slate-50"
                }`}
              >
                <MessageSquare size={16} className="shrink-0" />
                <span className="min-w-0 flex-1 truncate text-sm">
                  {conversation.title}
                </span>
                <button
                  onClick={(event) =>
                    handleDeleteConversation(conversation.id, event)
                  }
                  disabled={loading}
                  title="Delete conversation"
                  className="rounded-md p-1.5 text-slate-400 opacity-0 transition hover:bg-red-100 hover:text-red-600 group-hover:opacity-100 disabled:cursor-not-allowed"
                >
                  <Trash2 size={14} />
                </button>
              </div>
            ))
          )}
        </div>

        <div className="border-t border-slate-200 p-3">
          <p className="text-center text-xs text-slate-400">
            RetailPulse AI · Conversation History
          </p>
        </div>
      </aside>

      {/* Main Chat */}
      <div className="flex min-w-0 flex-1 flex-col">

        {/* Header */}
        <div className="flex items-center justify-between border-b border-slate-200 px-5 py-5">
          <div className="flex min-w-0 items-center gap-3">
            <button
              onClick={() => setSidebarOpen(!sidebarOpen)}
              title="Toggle conversation history"
              className="rounded-lg p-2 text-slate-500 transition hover:bg-slate-100"
            >
              <PanelLeft size={19} />
            </button>

            <div className="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl bg-indigo-100 text-indigo-600">
              <Sparkles size={23} />
            </div>

            <div className="min-w-0">
              <h2 className="truncate text-lg font-bold text-slate-800">
                RetailPulse AI Copilot
              </h2>
              <p className="text-xs text-slate-500">
                Powered by Gemini AI and business analytics
              </p>
            </div>
          </div>
        </div>

        {/* Data Notice */}
        <div className="border-b border-blue-100 bg-blue-50 px-6 py-3">
          <p className="text-xs text-blue-700">
            <strong>Data source:</strong> Historical Online Retail II
            dataset (2009–2011). Inventory inputs are simulated
            and demand forecasts are experimental.
          </p>
        </div>

        {/* Messages */}
        <div className="flex-1 space-y-6 overflow-y-auto bg-slate-50 p-6">
          {messages.map((message, index) => (
            <div
              key={`${activeConversationId ?? "new"}-${index}`}
              className={`flex gap-3 ${
                message.role === "user"
                  ? "justify-end"
                  : "justify-start"
              }`}
            >
              {message.role === "assistant" && (
                <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-indigo-100 text-indigo-600">
                  <Bot size={19} />
                </div>
              )}

              <div
                className={`max-w-[85%] rounded-2xl px-5 py-4 ${
                  message.role === "user"
                    ? "rounded-tr-sm bg-indigo-600 text-white"
                    : "rounded-tl-sm border border-slate-200 bg-white text-slate-700 shadow-sm"
                }`}
              >
                {message.role === "assistant" ? (
                  <div className="max-w-none break-words text-sm leading-7 text-slate-700 [&_h1]:mb-3 [&_h1]:mt-5 [&_h1]:text-lg [&_h1]:font-bold [&_h2]:mb-2 [&_h2]:mt-4 [&_h2]:text-base [&_h2]:font-bold [&_h3]:mb-2 [&_h3]:mt-3 [&_h3]:font-semibold [&_p]:mb-3 [&_p:last-child]:mb-0 [&_ul]:mb-3 [&_ul]:list-disc [&_ul]:space-y-1 [&_ul]:pl-6 [&_ol]:mb-3 [&_ol]:list-decimal [&_ol]:space-y-1 [&_ol]:pl-6 [&_strong]:font-bold [&_a]:text-indigo-600 [&_a]:underline [&_blockquote]:border-l-4 [&_blockquote]:border-indigo-300 [&_blockquote]:pl-3 [&_table]:my-3 [&_table]:w-full [&_table]:border-collapse [&_th]:border [&_th]:border-slate-200 [&_th]:bg-slate-50 [&_th]:px-3 [&_th]:py-2 [&_th]:text-left [&_td]:border [&_td]:border-slate-200 [&_td]:px-3 [&_td]:py-2">
                    <ReactMarkdown remarkPlugins={[remarkGfm]}>
                      {message.content}
                    </ReactMarkdown>
                  </div>
                ) : (
                  <p className="whitespace-pre-wrap break-words text-sm leading-7">
                    {message.content}
                  </p>
                )}
              </div>

              {message.role === "user" && (
                <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-slate-200 text-slate-600">
                  <User size={19} />
                </div>
              )}
            </div>
          ))}

          {/* Loading */}
          {loading && (
            <div className="flex items-center gap-3">
              <div className="flex h-9 w-9 items-center justify-center rounded-full bg-indigo-100 text-indigo-600">
                <Bot size={19} />
              </div>
              <div className="flex items-center gap-2 rounded-xl border border-slate-200 bg-white px-5 py-4 text-sm text-slate-500">
                <LoaderCircle size={17} className="animate-spin" />
                Gemini is analyzing your business data...
              </div>
            </div>
          )}

          {error && (
            <div className="mx-auto max-w-xl rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-700">
              {error}
            </div>
          )}

          <div ref={bottomRef} />
        </div>

        {/* Suggestions */}
        {messages.length === 1 && (
          <div className="border-t border-slate-200 bg-white px-6 py-4">
            <div className="mb-3 flex items-center gap-2 text-sm font-semibold text-slate-600">
              <MessageSquare size={16} />
              Suggested questions
            </div>
            <div className="flex flex-wrap gap-2">
              {suggestions.map((suggestion) => (
                <button
                  key={suggestion}
                  disabled={loading || historyLoading}
                  onClick={() => handleSend(suggestion)}
                  className="rounded-full border border-indigo-200 bg-indigo-50 px-3 py-2 text-xs text-indigo-700 transition hover:border-indigo-400 hover:bg-indigo-100 disabled:opacity-50"
                >
                  {suggestion}
                </button>
              ))}
            </div>
          </div>
        )}

        {/* Input */}
        <form
          onSubmit={(event) => {
            event.preventDefault();
            handleSend();
          }}
          className="border-t border-slate-200 bg-white p-5"
        >
          <div className="flex items-center gap-3 rounded-xl border border-slate-300 bg-slate-50 p-2 focus-within:border-indigo-500 focus-within:ring-2 focus-within:ring-indigo-100">
            <input
              type="text"
              value={question}
              onChange={(event) => setQuestion(event.target.value)}
              placeholder="Ask anything about your retail business..."
              disabled={loading || historyLoading}
              className="min-w-0 flex-1 bg-transparent px-3 py-2 text-sm text-slate-700 outline-none placeholder:text-slate-400"
            />
            <button
              type="submit"
              disabled={!question.trim() || loading || historyLoading}
              className="flex h-10 w-11 items-center justify-center rounded-lg bg-indigo-600 text-white transition hover:bg-indigo-700 disabled:cursor-not-allowed disabled:opacity-50"
            >
              <Send size={18} />
            </button>
          </div>
          <p className="mt-2 text-center text-xs text-slate-400">
            AI-generated insights. Verify important business decisions
            against the underlying data.
          </p>
        </form>
      </div>
    </div>
  );
}
