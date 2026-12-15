
// import { useEffect, useState } from "react"
import { useTranslation } from "react-i18next"
import { useTheme } from "next-themes"

const languages = [
    { code: "uz", label: "UZ" },
    { code: "ru", label: "RU" },
    { code: "en", label: "EN" },
    { code: "ja", label: "JA" },
] as const

export function LanguageSwitcher() {
    const { i18n } = useTranslation()
    const { resolvedTheme } = useTheme()

    const currentLanguage = (
        i18n.resolvedLanguage ?? i18n.language
    ).split("-")[0]

    const activeIndex = Math.max(
        0,
        languages.findIndex((language) => language.code === currentLanguage),
    )

    // const [previousIndex, setPreviousIndex] = useState(activeIndex)

    // const distance = Math.abs(activeIndex - previousIndex)
    // const duration = distance * 300

    // useEffect(() => {
    //     setPreviousIndex(activeIndex)
    // }, [activeIndex])

    const isDark = resolvedTheme === "dark"

    const activeStyle = isDark
        ? "bg-[#27272A] !text-white shadow-md shadow-black/30"
        : "bg-white !text-[#18181B] shadow-md shadow-black/10 ring-1 ring-black/10"

    return (
        <div
            className="relative isolate grid grid-cols-4 items-center gap-1 overflow-hidden rounded-[10px] border border-neutral-200/80 dark:border-neutral-700 bg-login-field p-1"
            aria-label="Language"
        >
            {/* Sliding active indicator */}
            <div
                aria-hidden="true"
                className={`pointer-events-none absolute bottom-1 left-1 top-1 z-0 w-[calc((100%-0.5rem-0.75rem)/4)] rounded-[6px] ${activeStyle}`}
                style={{
                    transform: `translateX(calc(${activeIndex} * (100% + 0.25rem)))`,
                    transition: "transform 300ms cubic-bezier(0.22, 1, 0.36, 1)",
                }}
            />

            {languages.map((language, index) => {
                const isActive = activeIndex === index

                return (
                    <button
                        key={language.code}
                        type="button"
                        onClick={() => {
                            void i18n.changeLanguage(language.code)
                        }}
                        aria-label={`Change language to ${language.label}`}
                        aria-pressed={isActive}
                        className={`relative z-10 rounded-md px-2.5 py-1.5 text-xs font-semibold transition-colors duration-200 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-inset ${isActive
                            ? isDark
                                ? "text-white"
                                : "text-[#18181B]"
                            : "text-muted-foreground hover:text-foreground"
                            }`}
                    >
                        {language.label}
                    </button>
                )
            })}
        </div>
    )
}
