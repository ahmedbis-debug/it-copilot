"use client";

import { useState, type FormEvent } from "react";
import Message from "./Message";

type ChatMessage = { role: "user" | "assistant"; text: string; sources?: string[] };

const API_URL = process.env.NEXT_PUBLIC_API_URL;

export default function ChatBox() {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [question, setQuestion] = useState("");
  const [loading, setLoading] = useState(false);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault(); // stop the browser from reloading the page
    if (!question.trim()) return;
    const asked = question;
    setMessages((old) => [...old, { role: "user", text: asked }]);
    setQuestion("");
    setLoading(true);
    try {
      const response = await fetch(`${API_URL}/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question: asked }),
      });
      if (!response.ok) throw new Error(`the API answered ${response.status}`);
      const data = await response.json();
      setMessages((old) => [...old, { role: "assistant", text: data.answer, sources: data.sources }]);
    } catch (error) {
      setMessages((old) => [...old, { role: "assistant", text: `Something went wrong: ${error}` }]);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="mx-auto flex max-w-2xl flex-col gap-3 p-6">
      <h1 className="text-2xl font-bold">IT Support Copilot</h1>
      <div className="flex flex-col gap-2">
        {messages.map((m, i) => (
          <Message key={i} role={m.role} text={m.text} sources={m.sources} />
        ))}
        {loading && <p className="text-sm text-gray-500">Thinking...</p>}
      </div>
      <form onSubmit={handleSubmit} className="flex gap-2">
        <input
          value={question}
          onChange={(event) => setQuestion(event.target.value)}
          placeholder="Describe the problem..."
          className="flex-1 rounded border p-2"
        />
                <button type="submit" disabled={loading} className="rounded bg-blue-600 px-4 py-2 text-white">
          Send
        </button>
        <button type="button" onClick={() => setMessages([])} className="rounded border px-4 py-2">
          Clear
        </button>
      </form>
    </div>
  );
}