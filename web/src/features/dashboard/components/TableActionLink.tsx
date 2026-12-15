import type { ReactNode } from "react"
import { ArrowRight } from "lucide-react"
import { Link } from "react-router-dom"

import { cn } from "@/lib/utils"

import { focusRing } from "../lib/styles"

interface TableActionLinkProps {
  to: string
  /** Unique accessible name, e.g. "Edit: Dilshod Karimov". */
  ariaLabel: string
  children: ReactNode
}

/** "Edit →" style link used in the last column of tables. */
export function TableActionLink({
  to,
  ariaLabel,
  children,
}: TableActionLinkProps) {
  return (
    <Link
      to={to}
      aria-label={ariaLabel}
      className={cn(
        "inline-flex items-center gap-1.5 rounded-sm underline-offset-4 hover:underline",
        focusRing,
      )}
    >
      {children}
      <ArrowRight aria-hidden className="size-3.5" />
    </Link>
  )
}