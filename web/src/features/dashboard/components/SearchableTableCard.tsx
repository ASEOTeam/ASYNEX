import type { ReactNode } from "react"
import { Search } from "lucide-react"

import { Input } from "@/components/ui/input"
import { cn } from "@/lib/utils"

import { cardClass } from "../lib/styles"

interface SearchableTableCardProps {
  /** Accessible name of the card. */
  label: string
  query: string
  onQueryChange: (value: string) => void
  searchPlaceholder: string
  /** Usually a <DataTable />. */
  children: ReactNode
}

/** Card with a 33%-wide search input on top and the table below it. */
export function SearchableTableCard({
  label,
  query,
  onQueryChange,
  searchPlaceholder,
  children,
}: SearchableTableCardProps) {
  return (
    <section
      aria-label={label}
      className={cn(cardClass, "flex flex-col gap-4 p-5")}
    >
      <div className="relative w-full sm:w-1/3 sm:min-w-[240px]">
        <Search
          aria-hidden
          className="pointer-events-none absolute left-3 top-1/2 size-4 -translate-y-1/2 text-login-muted"
        />
        <Input
          type="text"
          inputMode="search"
          enterKeyHint="search"
          autoComplete="off"
          value={query}
          onChange={(e) => onQueryChange(e.target.value)}
          placeholder={searchPlaceholder}
          aria-label={searchPlaceholder}
          className="h-10 rounded-[10px] border border-login-border/50 bg-login-field pl-9 pr-3 text-[13px] text-login-fg shadow-none transition-colors placeholder:text-login-muted hover:border-login-muted focus-visible:border-login-accent focus-visible:ring-[3px] focus-visible:ring-login-accent/25 md:text-[13px]"
        />
      </div>

      {children}
    </section>
  )
}