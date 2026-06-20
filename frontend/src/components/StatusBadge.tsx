export function StatusBadge({ status }: { status: string }) {
  return <span className={`badge badge-${status}`}>{status}</span>;
}

export function ConfidenceBadge({ confidence }: { confidence?: string | null }) {
  if (confidence === null || confidence === undefined) return <span className="badge badge-empty">—</span>;
  const value = Number(confidence);
  let cls = 'badge-red';
  if (value >= 0.85) cls = 'badge-green';
  else if (value >= 0.6) cls = 'badge-yellow';
  return <span className={`badge ${cls}`}>{value.toFixed(2)}</span>;
}
