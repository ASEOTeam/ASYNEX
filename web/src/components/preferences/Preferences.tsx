
import { LanguageSwitcher } from "./LanguageSwitcher"
import { ThemeToggle } from "./ThemeToggle"

type PreferencesProps = {
  className?: string
}

export function Preferences({ className }: PreferencesProps) {
  return (
    <div className={`flex items-center gap-2 ${className ?? ""}`}>
      <LanguageSwitcher />
      <ThemeToggle />
    </div>
  )
}
