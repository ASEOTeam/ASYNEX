import { Preferences } from "@/components/preferences/Preferences"
import { useAuth } from "@/features/auth/hooks/useAuth"

export function DashboardHeader() {
  const { user } = useAuth()
  const fullName = user
    ? `${user.first_name} ${user.last_name}`.trim() || user.login_id
    : ""

  return (
    <header className="flex h-[80px] shrink-0 items-center px-4 sm:px-5 border-b border-neutral-200/70 dark:border-neutral-800 gap-5">

      <div className="flex flex-1 items-center justify-between">
        <p>Japan Digital University</p>
        <p>{fullName}</p>
      </div>

      <Preferences />
    </header>
  )
}