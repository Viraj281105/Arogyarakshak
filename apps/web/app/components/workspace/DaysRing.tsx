import type { CaseDays } from "./caseDays";

/** The days a case has left, as a ring. The number and the words carry the meaning; the ring is decoration. */
export function DaysRing({ days, text, label }: { days: CaseDays; text: string; label: string }) {
  return (
    <p className="ws-ring" data-soon={days.soon || undefined}>
      <svg viewBox="0 0 80 80" aria-hidden="true" focusable="false">
        <circle cx="40" cy="40" r="35" />
        {days.share > 0 && <circle className="ws-ring-left" cx="40" cy="40" r="35" pathLength={100} strokeDasharray={`${days.share * 100} 100`} />}
      </svg>
      <strong>{text}</strong> <span>{label}</span>
    </p>
  );
}
