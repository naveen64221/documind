// All calls to the backend live here, so the UI code stays simple.

export type Source = { id: number; source: string; chunk: number; text?: string };

export type AskResponse = {
  answer: string;
  sources: Source[];
  usage?: { input_tokens: number; output_tokens: number };
  latency_ms?: number;
};

export type DocumentInfo = { name: string; chunks: number };

const BASE = "/api";

async function handle<T>(res: Response): Promise<T> {
  if (!res.ok) {
    let message = `Request failed (${res.status})`;
    try {
      const body = await res.json();
      if (typeof body.detail === "string") message = body.detail;
    } catch {
      /* response was not JSON */
    }
    throw new Error(message);
  }
  return res.json() as Promise<T>;
}

export async function ask(question: string): Promise<AskResponse> {
  const res = await fetch(`${BASE}/ask`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question }),
  });
  return handle<AskResponse>(res);
}

export async function uploadFile(file: File): Promise<{ file: string; chunks: number }> {
  const form = new FormData();
  form.append("file", file);
  const res = await fetch(`${BASE}/ingest`, { method: "POST", body: form });
  return handle(res);
}

export async function listDocuments(): Promise<DocumentInfo[]> {
  return handle<DocumentInfo[]>(await fetch(`${BASE}/documents`));
}
