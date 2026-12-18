"use client";

import { Check, Copy } from "lucide-react";
import { useRef, useState, type ComponentProps } from "react";
import Markdown, { type Components } from "react-markdown";
import remarkGfm from "remark-gfm";

function CodeBlock({ children }: ComponentProps<"pre">) {
  const ref = useRef<HTMLPreElement>(null);
  const [copied, setCopied] = useState(false);
  async function copy() {
    try {
      await navigator.clipboard.writeText(ref.current?.innerText ?? "");
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch {
      setCopied(false);
    }
  }
  return (
    <div className="group relative my-4">
      <pre ref={ref} className="overflow-x-auto rounded-xl border border-slate-800 bg-slate-950 p-4 pr-14 text-[13px] leading-relaxed text-slate-100 sm:text-sm [&_code]:bg-transparent [&_code]:p-0 [&_code]:text-slate-100">
        {children}
      </pre>
      <button
        type="button"
        onClick={copy}
        aria-label={copied ? "Kopiert" : "Code kopieren"}
        className="absolute right-2 top-2 inline-flex min-h-9 items-center gap-1 rounded-lg border border-slate-700 bg-slate-900/90 px-2.5 text-xs text-slate-300 hover:border-emerald-500/60 hover:text-emerald-300 focus-visible:outline-2 focus-visible:outline-emerald-400"
      >
        {copied ? <Check className="size-3.5" aria-hidden="true" /> : <Copy className="size-3.5" aria-hidden="true" />}
        <span>{copied ? "Kopiert" : "Kopieren"}</span>
      </button>
    </div>
  );
}

const components: Components = {
  a({ href, children }) {
    const external = typeof href === "string" && /^https?:\/\//i.test(href);
    return (
      <a
        href={href}
        className="break-words text-emerald-300 underline underline-offset-2 hover:text-emerald-200"
        {...(external ? { target: "_blank", rel: "noopener noreferrer" } : {})}
      >
        {children}
      </a>
    );
  },
  pre: CodeBlock,
  code({ className, children }) {
    return <code className={`${className ?? ""} rounded bg-slate-800 px-1.5 py-0.5 font-mono text-[0.9em] text-emerald-200`}>{children}</code>;
  },
  h1: ({ children }) => <h2 className="mt-8 text-2xl font-bold tracking-tight">{children}</h2>,
  h2: ({ children }) => <h2 className="mt-8 text-xl font-semibold">{children}</h2>,
  h3: ({ children }) => <h3 className="mt-6 text-lg font-semibold">{children}</h3>,
  h4: ({ children }) => <h4 className="mt-5 font-semibold">{children}</h4>,
  p: ({ children }) => <p className="my-3 leading-relaxed text-slate-300">{children}</p>,
  ul: ({ children }) => <ul className="my-3 list-disc space-y-1.5 pl-6 text-slate-300 marker:text-emerald-400">{children}</ul>,
  ol: ({ children }) => <ol className="my-3 list-decimal space-y-1.5 pl-6 text-slate-300 marker:text-emerald-400">{children}</ol>,
  li: ({ children }) => <li className="leading-relaxed">{children}</li>,
  blockquote: ({ children }) => <blockquote className="my-4 border-l-4 border-emerald-500/50 bg-emerald-500/5 px-4 py-1 text-slate-300">{children}</blockquote>,
  hr: () => <hr className="my-6 border-slate-800" />,
  strong: ({ children }) => <strong className="font-semibold text-slate-100">{children}</strong>,
  table: ({ children }) => <div className="my-4 overflow-x-auto rounded-xl border border-slate-800"><table className="w-full text-left text-sm">{children}</table></div>,
  thead: ({ children }) => <thead className="bg-slate-900 text-slate-400">{children}</thead>,
  th: ({ children }) => <th scope="col" className="p-2.5 font-semibold">{children}</th>,
  td: ({ children }) => <td className="border-t border-slate-800 p-2.5 text-slate-300">{children}</td>,
  // eslint-disable-next-line @next/next/no-img-element
  img: ({ src, alt }) => <img src={typeof src === "string" ? src : undefined} alt={alt ?? ""} loading="lazy" className="my-4 max-w-full rounded-xl" />,
};

/** Renders quest Markdown without raw HTML; GitHub-flavoured tables and lists are supported. */
export default function QuestMarkdown({ children }: { children: string }) {
  return (
    <div className="min-w-0 break-words text-[15px] sm:text-base">
      <Markdown remarkPlugins={[remarkGfm]} skipHtml components={components}>
        {children}
      </Markdown>
    </div>
  );
}
