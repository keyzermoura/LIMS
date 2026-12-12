import { useState, type FormEvent } from "react";

type Verification = {
  is_valid: boolean;
  report_number: string;
  version: number;
  is_latest: boolean;
  latest_report_number?: string | null;
};

export function PublicVerifyPage() {
  const [token, setToken] = useState("");
  const [result, setResult] = useState<Verification | null>(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function verify(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (busy || !token.trim()) return;
    setBusy(true);
    setResult(null);
    setError("");
    try {
      const response = await fetch(
        "/api/v1/public/reports/verify/" + encodeURIComponent(token.trim()),
        { credentials: "omit", cache: "no-store" },
      );
      if (!response.ok) {
        setError(response.status === 404 ? "Laudo não localizado." : "Não foi possível verificar o laudo.");
        return;
      }
      const data: Verification = await response.json();
      if (typeof data.is_valid !== "boolean" || typeof data.is_latest !== "boolean" ||
          typeof data.report_number !== "string" || typeof data.version !== "number") {
        setError("Resposta de verificação inválida.");
        return;
      }
      setResult(data);
    } catch {
      setError("Serviço de verificação indisponível.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className="mx-auto max-w-xl space-y-6 p-6">
      <h1 className="text-2xl font-semibold">Verificação Pública de Laudo</h1>
      <form onSubmit={verify} className="space-y-3">
        <label htmlFor="report-token" className="block">Token ou hash SHA-256</label>
        <input id="report-token" className="w-full rounded border p-2" value={token}
          onChange={(event) => { setToken(event.target.value); setResult(null); setError(""); }}
          required maxLength={256} disabled={busy} autoComplete="off" />
        <button type="submit" disabled={busy || !token.trim()} className="rounded bg-primary px-4 py-2 text-primary-foreground">
          {busy ? "Verificando…" : "Verificar"}
        </button>
      </form>
      {error && <p role="alert">{error}</p>}
      {result && (
        <section role="status" className="space-y-2 rounded border p-4">
          <p>{result.is_valid ? "Integridade confirmada pelo serviço." : "Integridade não confirmada."}</p>
          <p>Laudo: {result.report_number} — versão {result.version}</p>
          {!result.is_latest && <p>Versão substituída. Consulte a versão vigente: {result.latest_report_number ?? "não informada"}.</p>}
        </section>
      )}
    </main>
  );
}
