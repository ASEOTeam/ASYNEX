
import { flushSync } from "react-dom"
import { Moon, Sun } from "lucide-react"
import { useTheme } from "next-themes"
import { useTranslation } from "react-i18next"

type ViewTransitionDocument = Document & {
  startViewTransition?: (
    callback: () => void,
  ) => { finished: Promise<void> }
}

export function ThemeToggle() {
  const { theme, setTheme } = useTheme()
  const { t } = useTranslation()
  const isDark = theme === "dark"

  function handleThemeToggle(
    event: React.MouseEvent<HTMLButtonElement>,
  ) {
    const nextTheme = isDark ? "light" : "dark"
    const transitionDocument = document as ViewTransitionDocument

    const prefersReducedMotion = window.matchMedia(
      "(prefers-reduced-motion: reduce)",
    ).matches

    // Browser View Transition API qo'llab-quvvatlamasa,
    // oddiy theme switching ishlaydi.
    if (!transitionDocument.startViewTransition || prefersReducedMotion) {
      setTheme(nextTheme)
      return
    }

    const rect = event.currentTarget.getBoundingClientRect()

    const x = rect.left + rect.width / 2
    const y = rect.top + rect.height / 2

    const maxRadius = Math.hypot(
      Math.max(x, window.innerWidth - x),
      Math.max(y, window.innerHeight - y),
    )

    const root = document.documentElement

    root.style.setProperty("--theme-transition-x", `${x}px`)
    root.style.setProperty("--theme-transition-y", `${y}px`)
    root.style.setProperty("--theme-transition-radius", `${maxRadius}px`)

    const transition = transitionDocument.startViewTransition(() => {
      flushSync(() => {
        setTheme(nextTheme)
      })
    })

    const cleanup = () => {
      root.style.removeProperty("--theme-transition-x")
      root.style.removeProperty("--theme-transition-y")
      root.style.removeProperty("--theme-transition-radius")
    }

    transition.finished.then(cleanup, cleanup)
  }

  return (
    <>
      <button
        type="button"
        onClick={handleThemeToggle}
        aria-label={isDark ? t("switchToLight") : t("switchToDark")}
        title={isDark ? t("light") : t("dark")}
        className="inline-flex size-9 items-center justify-center rounded-[10px] border border-neutral-200/80 dark:border-neutral-700 bg-login-field text-login-fg transition-colors hover:bg-login-field/80 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-login-accent focus-visible:ring-offset-2"
      >
        {isDark ? (
          <Sun className="size-4" />
        ) : (
          <Moon className="size-4" />
        )}
      </button>

      <svg
        aria-hidden="true"
        className="absolute size-0"
        width="0"
        height="0"
      >
        <defs>
          <filter
            id="liquid-displacement"
            x="-10%"
            y="-10%"
            width="120%"
            height="120%"
          >
            <feTurbulence
              type="fractalNoise"
              baseFrequency="0.018"
              numOctaves="2"
              seed="8"
              result="noise"
            />
            <feDisplacementMap
              in="SourceGraphic"
              in2="noise"
              scale="12"
              xChannelSelector="R"
              yChannelSelector="G"
            />
          </filter>
        </defs>
      </svg>
    </>
  )
}
