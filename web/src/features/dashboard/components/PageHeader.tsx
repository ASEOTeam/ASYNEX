import type { ReactNode } from "react"

interface PageHeaderProps {
  title: string
  subtitle?: string
  action?: ReactNode
}

export function PageHeader({ title, subtitle, action }: PageHeaderProps) {
  return (
    <div className="flex flex-wrap items-center justify-between gap-4">
      <div>
        <h1 className="text-2xl font-semibold leading-tight tracking-tight sm:text-[28px]">
          {title}
        </h1>
        {subtitle && (
          <p className="mt-1.5 text-[13px] text-login-muted">{subtitle}</p>
        )}
      </div>

      {action}
    </div>
  )
}