
import { useId, useState, type FormEvent } from "react"
import { useTranslation } from "react-i18next"
import { ArrowRight, Loader2 } from "lucide-react"

import { Preferences } from "@/components/preferences/Preferences"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { cn } from "@/lib/utils"
import { Eye, EyeOff } from "lucide-react"

export interface LoginValues {
    email: string
    password: string
    remember: boolean
}

interface LoginPageProps {
    onSubmit?: (values: LoginValues) => Promise<void>
    forgotPasswordHref?: string
    helpHref?: string
    defaultEmail?: string
    publicStats?: {
        students: number
        teachers: number
    }
    serviceStatus?: "operational" | "degraded" | "offline"
}

const fieldClass = cn(
    "h-12 rounded-[10px] border border-login-border bg-login-field px-4 text-base md:text-base",
    "text-login-fg placeholder:text-login-muted shadow-none transition-colors",
    "hover:border-login-muted",
    "focus-visible:border-login-accent focus-visible:ring-[3px] focus-visible:ring-login-accent/25",
    "user-invalid:border-login-error aria-invalid:border-login-error",
)

function Wordmark({ className }: { className?: string }) {
    return (
        <span className={cn("text-[1.75rem] font-bold leading-none tracking-tight font-bbh", className)}>
            ASYNEX
        </span>
    )
}

export function LoginPage({
    onSubmit,
    forgotPasswordHref = "#",
    helpHref = "#",
    defaultEmail = "",
    publicStats,
    serviceStatus,
}: LoginPageProps) {
    const { t, i18n } = useTranslation("common")
    const uid = useId()

    const ids = {
        email: `${uid}-email`,
        password: `${uid}-password`,
        remember: `${uid}-remember`,
        error: `${uid}-error`,
    }

    const [email, setEmail] = useState(defaultEmail)
    const [password, setPassword] = useState("")
    const [remember, setRemember] = useState(false)
    const [submitting, setSubmitting] = useState(false)
    const [showPassword, setShowPassword] = useState(false)
    const [error, setError] = useState<string | null>(null)

    async function handleSubmit(event: FormEvent<HTMLFormElement>) {
        event.preventDefault()
        if (submitting) return

        if (!onSubmit) {
            setError(t("login.error.generic"))
            return
        }

        setError(null)
        setSubmitting(true)

        try {
            await onSubmit({ email, password, remember })
        } catch (err) {
            setError(
                err instanceof Error && err.message
                    ? err.message
                    : t("login.error.generic"),
            )
        } finally {
            setSubmitting(false)
        }
    }

    const nf = new Intl.NumberFormat(i18n.language)
    const hasModule = Boolean(serviceStatus || publicStats)
    const describedBy = error ? ids.error : undefined

    return (
        <div className="relative grid min-h-dvh bg-login-form text-login-fg lg:grid-cols-[clamp(480px,40%,640px)_1fr]">
            {/* Preferences */}
            <div className="absolute right-6 top-6 z-50">
                <Preferences />
            </div>

            {/* Brand panel */}
            <aside className="hidden flex-col justify-between border-r border-login-brand-surface bg-login-brand p-16 text-login-brand-fg lg:flex xl:p-20">
                <Wordmark />

                <div className="max-w-[34rem]">
                    <p className="text-[clamp(2rem,3.2vw,2.75rem)] font-semibold leading-[1.15] tracking-tight text-balance">
                        {t("login.brand.headline")}
                    </p>

                    <p className="mt-5 max-w-md text-[1.0625rem] leading-relaxed text-login-brand-muted">
                        {t("login.brand.subcopy")}
                    </p>

                    {hasModule && (
                        <section className="mt-12 rounded-2xl border border-white/10 bg-login-brand-surface p-6">
                            {serviceStatus === "operational" && (
                                <p className="flex items-center gap-2.5 text-sm">
                                    <span
                                        aria-hidden
                                        className="size-2 shrink-0 rounded-full bg-login-success ring-4 ring-login-success/20"
                                    />
                                    <span className="font-semibold">
                                        {t("login.status.title")}
                                    </span>
                                    <span className="text-login-brand-muted">
                                        {t("login.status.detail")}
                                    </span>
                                </p>
                            )}

                            {publicStats && (
                                <dl
                                    className={cn(
                                        "grid grid-cols-2 gap-6",
                                        serviceStatus && "mt-5 border-t border-white/10 pt-5",
                                    )}
                                >
                                    <div className="flex flex-col-reverse gap-1">
                                        <dt className="text-sm text-login-brand-muted">
                                            {t("login.stats.students")}
                                        </dt>
                                        <dd className="text-[1.75rem] font-semibold leading-none tabular-nums">
                                            {nf.format(publicStats.students)}
                                        </dd>
                                    </div>

                                    <div className="flex flex-col-reverse gap-1">
                                        <dt className="text-sm text-login-brand-muted">
                                            {t("login.stats.teachers")}
                                        </dt>
                                        <dd className="text-[1.75rem] font-semibold leading-none tabular-nums">
                                            {nf.format(publicStats.teachers)}
                                        </dd>
                                    </div>
                                </dl>
                            )}
                        </section>
                    )}

                    <p className="mt-6 text-sm text-login-brand-muted">
                        Japan Digital University
                    </p>
                </div>

                <footer className="text-sm text-login-brand-subtle">
                    {t("login.brand.copyright", {
                        year: new Date().getFullYear(),
                    })}
                </footer>
            </aside>

            {/* Form panel */}
            <main className="flex min-h-dvh flex-col">
                <div className="px-6 pt-6 lg:hidden">
                    <Wordmark />
                </div>

                <div className="flex flex-1 items-center justify-center px-6 py-10 lg:pb-[8vh]">
                    <div className="w-full max-w-[400px]">
                        <p className="text-xs font-semibold uppercase tracking-[0.08em] text-login-accent-text">
                            {t("login.eyebrow")}
                        </p>

                        <h1 className="mt-3 text-[2rem] font-semibold leading-tight tracking-tight">
                            {t("login.title")}
                        </h1>

                        <p className="mt-2 text-[0.9375rem] leading-relaxed text-login-muted">
                            {t("login.subtitle")}
                        </p>

                        <form
                            onSubmit={handleSubmit}
                            className="mt-8 space-y-5"
                            aria-busy={submitting}
                        >
                            <div className="space-y-2">
                                <Label htmlFor={ids.email} className="text-sm font-medium text-login-fg">
                                    {t("login.email")}
                                </Label>

                                <Input
                                    id={ids.email}
                                    type="email"
                                    inputMode="email"
                                    autoComplete="username"
                                    required
                                    value={email}
                                    onChange={(e) => {
                                        setEmail(e.target.value)
                                        setError(null)
                                    }}
                                    aria-invalid={error ? true : undefined}
                                    aria-describedby={describedBy}
                                    className={fieldClass}
                                />
                            </div>

                            <div className="space-y-2">
                                <Label
                                    htmlFor={ids.password}
                                    className="text-sm font-medium text-login-fg"
                                >
                                    {t("login.password")}
                                </Label>

                                <div className="relative">
                                    <Input
                                        id={ids.password}
                                        type={showPassword ? "text" : "password"}
                                        autoComplete="current-password"
                                        required
                                        value={password}
                                        onChange={(e) => {
                                            setPassword(e.target.value)
                                            setError(null)
                                        }}
                                        aria-invalid={error ? true : undefined}
                                        aria-describedby={describedBy}
                                        className={cn(fieldClass, "pr-11")}
                                    />

                                    <button
                                        type="button"
                                        onClick={() => setShowPassword((prev) => !prev)}
                                        aria-label={showPassword ? "Hide password" : "Show password"}
                                        className="absolute inset-y-0 right-0 flex items-center justify-center px-3 text-login-muted transition-colors hover:text-login-fg focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-login-accent rounded-r-md"
                                    >
                                        {showPassword ? (
                                            <EyeOff className="size-4" />
                                        ) : (
                                            <Eye className="size-4" />
                                        )}
                                    </button>
                                </div>
                            </div>

                            <div className="flex flex-wrap items-center justify-between gap-x-4 gap-y-2">
                                <div className="flex items-center gap-2.5">
                                    <input
                                        id={ids.remember}
                                        type="checkbox"
                                        checked={remember}
                                        onChange={(e) => setRemember(e.target.checked)}
                                        className="size-[18px] cursor-pointer rounded-[5px] accent-login-accent focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-login-accent"
                                    />

                                    <Label
                                        htmlFor={ids.remember}
                                        className="cursor-pointer text-sm font-normal text-login-fg"
                                    >
                                        {t("login.remember")}
                                    </Label>
                                </div>

                                <a
                                    href={forgotPasswordHref}
                                    className="rounded-sm text-sm font-medium text-login-accent-text underline-offset-4 hover:underline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-login-accent"
                                >
                                    {t("login.forgot")}
                                </a>
                            </div>

                            {error && (
                                <p
                                    id={ids.error}
                                    role="alert"
                                    className="text-sm font-medium text-login-error"
                                >
                                    {error}
                                </p>
                            )}

                            <Button
                                type="submit"
                                disabled={submitting}
                                className={cn(
                                    "group h-12 w-full rounded-[10px] bg-login-accent text-base font-semibold text-white shadow-none",
                                    "hover:bg-[#1D4ED8] disabled:opacity-80",
                                    "focus-visible:ring-[3px] focus-visible:ring-login-accent/40 focus-visible:ring-offset-2 ring-offset-login-form",
                                )}
                            >
                                {submitting ? t("login.submitting") : t("login.submit")}

                                {submitting ? (
                                    <Loader2 aria-hidden className="animate-spin motion-reduce:animate-none" />
                                ) : (
                                    <ArrowRight
                                        aria-hidden
                                        className="transition-transform group-hover:translate-x-0.5 motion-reduce:transition-none"
                                    />
                                )}
                            </Button>
                        </form>

                        <div className="mt-8 space-y-2 border-t border-login-border/30 pt-6 text-sm">
                            <p className="text-login-muted">{t("login.accessNote")}</p>

                            <p className="text-login-muted">
                                {t("login.helpQuestion")}{" "}
                                <a
                                    href={helpHref}
                                    className="rounded-sm font-medium text-login-accent-text underline-offset-4 hover:underline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-login-accent"
                                >
                                    {t("login.helpLink")}
                                </a>
                            </p>
                        </div>
                    </div>
                </div>
            </main>
        </div>
    )
}
