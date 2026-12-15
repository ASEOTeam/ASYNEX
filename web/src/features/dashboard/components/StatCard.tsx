import type { ReactNode } from "react"

import { cn } from "@/lib/utils"

import { cardClass, successText } from "../lib/styles"

interface StatGridProps {
    /** Accessible name of the whole group of cards. */
    label: string
    children: ReactNode
}

export function StatGrid({ label, children }: StatGridProps) {
    return (
        <section aria-label={label}>
            <dl className="grid gap-5 sm:grid-cols-2 xl:grid-cols-4">{children}</dl>
        </section>
    )
}

interface StatCardProps {
    label: string
    value: string
    /** Small green line under the value. */
    children: ReactNode
}

export function StatCard({ label, value, children }: StatCardProps) {
    return (
        <div className={cn(cardClass, "p-[18px]")}>
            <dt className="text-[13px] text-login-muted">{label}</dt>
            <dd className="mt-2.5 text-[28px] font-semibold leading-none tracking-tight tabular-nums">
                {value}
            </dd>
            <dd
                className={cn(
                    "mt-3.5 flex flex-wrap items-center gap-x-1.5 text-xs",
                    successText,
                )}
            >
                {children}
            </dd>
        </div>
    )
}