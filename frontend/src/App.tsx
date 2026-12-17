import { FormEvent, useEffect, useRef, useState } from "react";
import ReactMarkdown from "react-markdown";
import { ask, listDocuments, uploadFile, DocumentInfo, Source } from "./api";

// Change this to your own repository link.
const GITHUB_URL = "https://github.com/naveen64221/documind";

const EXAMPLES = [
  "When can engineers join on-call?",
  "Can I deploy on Friday afternoon?",
  "What is the vacation policy?",
];

const STACK = ["React", "TypeScript", "FastAPI", "ChromaDB", "Claude API", "Docker"];

type Message =
  | { role: "user"; text: string }
  | { role: "bot"; text: string; sources: Source[]; tokens?: number; ms?: number }
  | { role: "error"; text: string };

export default function App() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [question, setQuestion] = useState("");
  const [loading, setLoading] = useState(false);
  const [docs, setDocs] = useState<DocumentInfo[]>([]);
  const [uploadStatus, setUploadStatus] = useState("");
  const [openSource, setOpenSource] = useState<string | null>(null);
  const bottomRef = useRef<HTMLDivElement>(null);
  const fileRef = useRef<HTMLInputElement>(null);

  async function refreshDocs() {
    try {
      setDocs(await listDocuments());
    } catch {
      /* backend not running yet; the chat will show the error when used */
    }
  }

  useEffect(() => {
    refreshDocs();
  }, []);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  async function send(text: string) {
    const q = text.trim();
    if (q.length < 3 || loading) return;
    setMessages((m) => [...m, { role: "user", text: q }]);
    setQuestion("");
    setLoading(true);
    try {
      const res = await ask(q);
      const tokens = res.usage ? res.usage.input_tokens + res.usage.output_tokens : undefined;
      // Show only the sources the answer actually cites, like [1] or [2].
      const cited = new Set([...res.answer.matchAll(/\[(\d+)\]/g)].map((x) => Number(x[1])));
      const sources = res.sources.filter((s) => cited.has(s.id));
      setMessages((m) => [
        ...m,
        { role: "bot", text: res.answer, sources, tokens, ms: res.latency_ms },
      ]);
    } catch (err) {
      setMessages((m) => [...m, { role: "error", text: (err as Error).message }]);
    } finally {
      setLoading(false);
    }
  }

  function onSubmit(e: FormEvent) {
    e.preventDefault();
    send(question);
  }

  async function onUpload(file: File | undefined) {
    if (!file) return;
    setUploadStatus(`Uploading ${file.name}...`);
    try {
      const res = await uploadFile(file);
      setUploadStatus(`Added ${res.file} (${res.chunks} chunks)`);
      refreshDocs();
    } catch (err) {
      setUploadStatus(`Upload failed: ${(err as Error).message}`);
    } finally {
      if (fileRef.current) fileRef.current.value = "";
    }
  }

  return (
    <div className="layout">
      <aside className="sidebar">
        <div className="brand">
          <span className="logo">D</span>
          <div>
            <div className="brand-name">DocuMind</div>
            <div className="brand-sub">Ask your documents</div>
          </div>
        </div>

        <button className="upload-btn" onClick={() => fileRef.current?.click()}>
          + Upload document
        </button>
        <input
          ref={fileRef}
          type="file"
          accept=".txt,.md,.pdf"
          hidden
          onChange={(e) => onUpload(e.target.files?.[0])}
        />
        <div className="hint">.txt, .md or .pdf</div>
        {uploadStatus && <div className="status">{uploadStatus}</div>}

        <div className="section-title">Documents ({docs.length})</div>
        <ul className="docs">
          {docs.length === 0 && <li className="muted">No documents yet</li>}
          {docs.map((d) => (
            <li key={d.name} title={d.name}>
              <span className="doc-name">{d.name}</span>
              <span className="doc-chunks">{d.chunks}</span>
            </li>
          ))}
        </ul>

        <div className="sidebar-footer">
          <div className="section-title">Built with</div>
          <div className="stack">
            {STACK.map((s) => (
              <span key={s} className="badge">{s}</span>
            ))}
          </div>
          <a className="gh" href={GITHUB_URL} target="_blank" rel="noreferrer">
            View source on GitHub →
          </a>
        </div>
      </aside>

      <section className="main">
        <div className="chat">
          {messages.length === 0 && (
            <div className="empty">
              <h1>Ask anything about your documents</h1>
              <p>
                Answers use only your files and cite their sources. If the answer
                is not in your documents, DocuMind says so instead of guessing.
              </p>
              <div className="examples">
                {EXAMPLES.map((ex) => (
                  <button key={ex} className="example" onClick={() => send(ex)}>
                    {ex}
                  </button>
                ))}
              </div>
            </div>
          )}

          {messages.map((m, i) => (
            <div key={i} className={`msg ${m.role}`}>
              <div className="bubble">
                {m.role === "bot" ? <ReactMarkdown>{m.text}</ReactMarkdown> : m.text}
              </div>
              {m.role === "bot" && (
                <>
                  {m.sources.length > 0 && (
                    <div className="sources">
                      {m.sources.map((s) => {
                        const key = `${i}-${s.id}`;
                        return (
                          <button
                            key={key}
                            className={`chip ${openSource === key ? "active" : ""}`}
                            onClick={() => setOpenSource(openSource === key ? null : key)}
                          >
                            [{s.id}] {s.source} · chunk {s.chunk}
                          </button>
                        );
                      })}
                    </div>
                  )}
                  {m.sources.map((s) =>
                    openSource === `${i}-${s.id}` && s.text ? (
                      <blockquote key={s.id} className="quote">
                        {s.text}
                      </blockquote>
                    ) : null
                  )}
                  <div className="meta">
                    {m.tokens !== undefined && `${m.tokens.toLocaleString()} tokens`}
                    {m.ms !== undefined && ` · ${(m.ms / 1000).toFixed(1)}s`}
                    {m.sources.length > 0 && " · click a source to see the exact text"}
                  </div>
                </>
              )}
            </div>
          ))}

          {loading && (
            <div className="msg bot">
              <div className="bubble thinking">Searching your documents...</div>
            </div>
          )}
          <div ref={bottomRef} />
        </div>

        <form className="composer" onSubmit={onSubmit}>
          <input
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            placeholder="Ask a question about your documents..."
            maxLength={1000}
          />
          <button type="submit" disabled={loading || question.trim().length < 3}>
            Ask
          </button>
        </form>
      </section>
    </div>
  );
}
