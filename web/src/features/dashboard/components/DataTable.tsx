import { useMemo, useState, type ReactNode } from "react"
import { ArrowDown, ArrowUp } from "lucide-react"
import { useTranslation } from "react-i18next"

import { cn } from "@/lib/utils"

export interface DataTableColumn<T> {
  /** Unique column id (also used as the sort key). */
  id: string
  /** Already translated header content. */
  header: ReactNode
  cell: (row: T) => ReactNode
  /**
   * Value the column is sorted by. Omit it to make the column non-sortable.
   * For translated columns return the translated label, so the order matches
   * what the user sees.
   */
  sortValue?: (row: T) => string | number
  headerClassName?: string
  cellClassName?: string
}

type SortDirection = "asc" | "desc"

interface SortState {
  columnId: string
  direction: SortDirection
}

export interface DataTableProps<T> {
  columns: readonly DataTableColumn<T>[]
  data: readonly T[]
  getRowId: (row: T) => string
  /** Accessible name of the table (not shown visually). */
  caption: string
  /** Shown when `data` is empty. */
  emptyMessage?: ReactNode
  initialSort?: SortState
  className?: string
}

const focusRing =
  "focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-login-accent-text"

/**
 * Generic table with click-to-sort headers.
 * Click cycle on a sortable header: ascending -> descending -> original order.
 */
export function DataTable<T>({
  columns,
  data,
  getRowId,
  caption,
  emptyMessage,
  initialSort,
  className,
}: DataTableProps<T>) {
  const { i18n } = useTranslation()
  const [sort, setSort] = useState<SortState | null>(initialSort ?? null)

  const rows = useMemo(() => {
    if (!sort) return data

    const getValue = columns.find((c) => c.id === sort.columnId)?.sortValue
    if (!getValue) return data

    const collator = new Intl.Collator(i18n.language, {
      numeric: true,
      sensitivity: "base",
    })
    const sign = sort.direction === "asc" ? 1 : -1

    return [...data].sort((a, b) => {
      const va = getValue(a)
      const vb = getValue(b)

      if (typeof va === "number" && typeof vb === "number") {
        return (va - vb) * sign
      }
      return collator.compare(String(va), String(vb)) * sign
    })
  }, [columns, data, sort, i18n.language])

  function toggleSort(columnId: string) {
    setSort((current) => {
      if (current?.columnId !== columnId) return { columnId, direction: "asc" }
      if (current.direction === "asc") return { columnId, direction: "desc" }
      return null
    })
  }

  return (
    <div
      className={cn(
        "overflow-x-auto rounded-[10px] border border-login-border/20 dark:border-login-border/40",
        className,
      )}
    >
      <table className="w-full min-w-[640px] border-collapse text-left text-[13px]">
        <caption className="sr-only">{caption}</caption>

        <thead className="bg-[#F5F7FB] dark:bg-neutral-900">
          <tr>
            {columns.map((column) => {
              const sortable = Boolean(column.sortValue)
              const direction =
                sort?.columnId === column.id ? sort.direction : null

              return (
                <th
                  key={column.id}
                  scope="col"
                  aria-sort={
                    sortable
                      ? direction === "asc"
                        ? "ascending"
                        : direction === "desc"
                          ? "descending"
                          : "none"
                      : undefined
                  }
                  className={cn(
                    "px-3 py-3 text-[11px] font-medium uppercase tracking-wide text-login-muted",
                    column.headerClassName,
                  )}
                >
                  {sortable ? (
                    <button
                      type="button"
                      onClick={() => toggleSort(column.id)}
                      className={cn(
                        "inline-flex items-center gap-1 rounded-sm uppercase transition-colors hover:text-login-fg",
                        direction && "text-login-fg",
                        focusRing,
                      )}
                    >
                      {column.header}
                      {direction === "asc" && (
                        <ArrowUp aria-hidden className="size-3" />
                      )}
                      {direction === "desc" && (
                        <ArrowDown aria-hidden className="size-3" />
                      )}
                    </button>
                  ) : (
                    column.header
                  )}
                </th>
              )
            })}
          </tr>
        </thead>

        <tbody>
          {rows.length === 0 ? (
            <tr className="border-t border-login-border/20 dark:border-login-border/40">
              <td
                colSpan={columns.length}
                className="px-3 py-10 text-center text-login-muted"
              >
                {emptyMessage}
              </td>
            </tr>
          ) : (
            rows.map((row) => (
              <tr
                key={getRowId(row)}
                className="border-t border-login-border/20 transition-colors hover:bg-[#F5F7FB]/60 dark:border-login-border/40 dark:hover:bg-neutral-900/60"
              >
                {columns.map((column) => (
                  <td
                    key={column.id}
                    className={cn("px-3 py-3.5 text-login-fg", column.cellClassName)}
                  >
                    {column.cell(row)}
                  </td>
                ))}
              </tr>
            ))
          )}
        </tbody>
      </table>
    </div>
  )
}