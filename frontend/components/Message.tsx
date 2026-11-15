type MessageProps = {
  role: "user" | "assistant";
  text: string;
  sources?: string[];
};

export default function Message({ role, text, sources = [] }: MessageProps) {
  const isUser = role === "user";
  return (
    <div className={`rounded-lg p-3 ${isUser ? "self-end bg-blue-100" : "self-start bg-gray-100"}`}>
      <p className="whitespace-pre-wrap">{text}</p>
      {sources.length > 0 && (
        <p className="mt-2 text-xs text-gray-500">Sources: {sources.join(", ")}</p>
      )}
    </div>
  );
}