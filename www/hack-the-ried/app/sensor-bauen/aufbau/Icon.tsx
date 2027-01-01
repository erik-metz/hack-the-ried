import type { ReactNode } from "react";
import type { IconName } from "@/lib/aufbauData";

const O = "#ff7a00", G = "#cbd5e1", D = "#334155", B = "#3d8bfd", W = "#fff";

const BILDER: Record<IconName, ReactNode> = {
  brille: <><path d="M6 26h52" /><path d="M8 26h20v8a10 10 0 0 1-20 0zM36 26h20v8a10 10 0 0 1-20 0z" fill="#bfe3f7" /></>,
  kolben: <><path d="M38 20 52 6l6 6-14 14z" fill={B} /><path d="m34 24 6-6 6 6-6 6z" fill={D} /><path d="m36 26 2 2-18 20-4 2 2-4z" fill={G} /><path d="M8 58h20" /><path d="M14 44c-3-3 2-5-1-8" stroke={O} /></>,
  zinn: <><ellipse cx="32" cy="16" rx="20" ry="8" fill={D} /><path d="M18 20v24h28V20" fill={G} /><path d="M18 28h28M18 36h28" /><ellipse cx="32" cy="48" rx="20" ry="8" fill={D} /><path d="M46 30c8 0 10 6 12 16" /></>,
  seitenschneider: <><path d="M26 34C18 42 14 50 14 60M38 34c8 8 12 16 12 26" stroke={O} strokeWidth="7" /><path d="M32 30 24 8c8 2 10 10 8 22zM32 30l8-22c-8 2-10 10-8 22z" fill={G} /><circle cx="32" cy="31" r="5" fill={W} /></>,
  abisolierer: <><path d="M26 32C18 40 14 50 14 60M38 32c8 8 12 18 12 28" stroke={B} strokeWidth="7" /><path d="M20 6h10v24h-4zM44 6H34v24h4z" fill={G} /><path d="M30 12h4M30 18h4M30 24h4" /></>,
  inbus: <path d="M14 10h10v32h30v10H14z" fill={G} />,
  schluessel: <path d="M20 6v12l6 4 6-4V6a14 14 0 0 1 2 24v24a8 8 0 0 1-16 0V30A14 14 0 0 1 20 6z" fill={G} transform="rotate(35 32 32)" />,
  kleber: <><path d="M14 14h32v14H30l-4 26H14l4-26h-4z" fill={O} /><path d="M46 17h6l6 4-6 4h-6z" fill={G} /><path d="M58 28c3 5 3 8 0 8s-3-3 0-8z" fill="#ffe9a8" /><path d="M30 32h6l-4 8" /></>,
  multimeter: <><rect x="14" y="6" width="36" height="50" rx="5" fill="#ffd23f" /><rect x="20" y="12" width="24" height="12" fill="#dbe7d3" /><circle cx="32" cy="36" r="8" fill={W} /><path d="m32 36 4-6" /><path d="M24 50v8M40 50v8" stroke="#e5383b" /></>,
  stift: <><path d="m12 52 4-12L44 12l8 8-28 28z" fill={D} /><path d="m16 40 8 8-12 4z" fill={W} /><path d="m38 18 8 8" stroke={W} /></>,
  matte: <><path d="M4 42 20 22h40L44 42z" fill="#4cb963" /><path d="M4 42v5h40l16-20v-5M14 36h34M24 24 12 41" /></>,
  lueften: <><rect x="10" y="8" width="44" height="48" fill="#bfe3f7" /><path d="M10 8l20 8v48l-20-8z" fill={W} /><path d="M38 24c6-4 8 4 14 0M38 36c6-4 8 4 14 0" /></>,
  heiss: <><path d="M32 4 62 58H2z" fill="#ffd23f" /><path d="M22 48c-4-6 4-8 0-14M32 48c-4-6 4-8 0-14M42 48c-4-6 4-8 0-14" /></>,
  antenne: <><path d="M32 24v36M22 60h20" /><circle cx="32" cy="20" r="5" fill={O} /><path d="M20 32a17 17 0 0 1 0-24M44 32a17 17 0 0 0 0-24M12 38a27 27 0 0 1 0-36M52 38a27 27 0 0 0 0-36" /></>,
  hand: <path d="M20 58c-4-8-12-16-12-20s6-4 10 2V14c0-5 7-5 7 0v14V8c0-5 7-5 7 0v20V11c0-5 7-5 7 0v19V18c0-5 7-5 7 0v24c0 8-4 12-6 16z" fill="#f7d7b5" />,
  klick: <><path d="M32 4v22M22 17l10 10 10-10" stroke={O} strokeWidth="6" /><path d="M8 40h14v8h20v-8h14v18H8z" fill={G} /><path d="M10 32 4 26M54 32l6-6" /></>,
  auge: <><path d="M4 32c14-22 42-22 56 0-14 22-42 22-56 0z" fill={W} /><circle cx="32" cy="32" r="10" fill={B} /><circle cx="32" cy="32" r="4" fill={D} /></>,
  drehen: <><path d="M12 34a20 20 0 1 1 8 16" stroke={O} strokeWidth="6" /><path d="M12 46l9 5-3 10" stroke={O} strokeWidth="6" /></>,
  pause: <><circle cx="32" cy="34" r="24" fill={W} /><path d="M32 18v16l10 8M26 4h12" /></>,
  team: <><circle cx="20" cy="20" r="9" fill="#f7d7b5" /><circle cx="44" cy="20" r="9" fill="#f7d7b5" /><path d="M4 56c0-28 32-28 32 0z" fill={O} /><path d="M30 56c0-26 30-28 30 0z" fill={B} /></>,
  laptop: <><rect x="12" y="10" width="40" height="30" rx="3" fill={G} /><path d="m22 26 7 7 13-14" stroke="#15803d" strokeWidth="5" /><path d="M4 46h56l-4 8H8z" fill={W} /></>,
  usb: <><path d="M24 30h16v18a8 8 0 0 1-16 0z" fill={D} /><rect x="26" y="14" width="12" height="16" rx="2" fill={G} /><path d="M32 56v8M10 18l6 4M10 32h8M54 18l-6 4M54 32h-8" /></>,
  karte: <><path d="m4 14 18-6 20 6 18-6v42l-18 6-20-6-18 6z" fill="#dcefd8" /><path d="M22 8v42M42 14v42" /><path d="M32 46c-16-18-8-28 0-28s16 10 0 28z" fill={O} /><circle cx="32" cy="29" r="4" fill={W} /></>,
  schrauben: <><path d="M10 8h44v10H10z" fill={G} /><path d="M26 18h12v34l-6 8-6-8zM26 28l12-5M26 36l12-5M26 44l12-5" fill={G} /></>,
  schloss: <><path d="M20 28V18a12 12 0 0 1 24 0v10" strokeWidth="5" /><rect x="12" y="28" width="40" height="30" rx="4" fill="#ffd23f" /><circle cx="32" cy="40" r="4" fill={D} /><path d="M32 42v8" strokeWidth="4" /></>,
  wasser: <path d="M32 4c-26 34-18 54 0 54s26-20 0-54z" fill="#8fd0f5" />,
};

export default function Icon({ name, className }: { name: IconName; className?: string }) {
  return <svg viewBox="0 0 64 64" aria-hidden className={className} fill="none" stroke="#12171c" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">{BILDER[name]}</svg>;
}
