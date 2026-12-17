import { GraduationCap } from 'lucide-react'

import { cn } from '@/lib/utils'

/** ASYNEX logotipi: gradientli belgi + nom. Faqat bezak uchun. */
export function BrandMark({
  name,
  subtitle,
  className,
}: {
  name: string
  subtitle?: string
  className?: string
}) {
  return (
    <div className={cn('flex items-center gap-2.5', className)}>
      <span className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-gradient-to-br from-[var(--primary)] to-[var(--accent)] text-white shadow-md shadow-[var(--primary)]/30">
        <GraduationCap className="h-5 w-5" />
      </span>
      <span className="flex min-w-0 flex-col leading-tight">
        <span className="font-bold tracking-tight">{name}</span>
        {subtitle && (
          <span className="truncate text-[11px] font-medium text-[var(--muted-foreground)]">
            {subtitle}
          </span>
        )}
      </span>
    </div>
  )
}
