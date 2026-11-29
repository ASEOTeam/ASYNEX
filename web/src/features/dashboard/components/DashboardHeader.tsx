import { Preferences } from "@/components/preferences/Preferences"

export function DashboardHeader() {
  return (
    <header className="flex h-[80px] shrink-0 items-center px-4 sm:px-5 border-b border-neutral-200/70 dark:border-neutral-800 gap-5">

      <div className="flex flex-1 items-center justify-between">
        <p>Japan Digital University</p>
        <p>Dilshod Karimov</p>
      </div>

      <Preferences />
    </header>
  )
}