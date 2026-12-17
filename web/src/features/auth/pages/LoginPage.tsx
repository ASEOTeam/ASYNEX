import { zodResolver } from '@hookform/resolvers/zod'
import { CalendarDays, ClipboardCheck, Loader2, Megaphone, Moon, Sun } from 'lucide-react'
import { useMemo, useState } from 'react'
import { useForm } from 'react-hook-form'
import { useTranslation } from 'react-i18next'
import { Navigate, useNavigate } from 'react-router-dom'
import { z } from 'zod'

import { ApiError } from '@/api/client'
import { BrandMark } from '@/components/BrandMark'
import { Button } from '@/components/ui/button'
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from '@/components/ui/card'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { SUPPORTED_LANGUAGES } from '@/i18n'
import { useTheme } from '@/lib/themeContext'

import { StudentPortalAccessError } from '../context/AuthProvider'
import { useAuth } from '../hooks/useAuth'

export function LoginPage() {
  const { t, i18n } = useTranslation()
  const { theme, toggleTheme } = useTheme()
  const { status, login, sessionMessage, clearSessionMessage } = useAuth()
  const navigate = useNavigate()
  const [submitError, setSubmitError] = useState<string | null>(null)

  const loginSchema = useMemo(
    () =>
      z.object({
        loginId: z.string().trim().min(1, t('auth.validation.loginIdRequired')),
        password: z.string().min(1, t('auth.validation.passwordRequired')),
        remember: z.boolean(),
      }),
    [t],
  )

  type LoginFormValues = z.infer<typeof loginSchema>

  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<LoginFormValues>({
    resolver: zodResolver(loginSchema),
    defaultValues: {
      loginId: '',
      password: '',
      remember: true,
    },
  })

  if (status === 'authenticated') {
    return <Navigate to="/dashboard" replace />
  }

  async function onSubmit(values: LoginFormValues) {
    setSubmitError(null)
    clearSessionMessage()
    try {
      await login(values)
      navigate('/dashboard', { replace: true })
    } catch (err) {
      if (err instanceof StudentPortalAccessError) {
        setSubmitError(err.message)
      } else if (err instanceof ApiError) {
        if (err.status === 429) {
          setSubmitError(t('auth.rateLimited'))
        } else if (err.status === 401) {
          setSubmitError(t('auth.invalidCredentials'))
        } else {
          setSubmitError(err.message)
        }
      } else {
        setSubmitError(t('auth.invalidCredentials'))
      }
    }
  }

  const bannerMessage = submitError ?? sessionMessage

  const controls = (
    <div className="flex items-center gap-2">
      <select
        aria-label={t('controls.language')}
        value={i18n.language}
        onChange={(e) => void i18n.changeLanguage(e.target.value)}
        className="h-9 rounded-lg border border-[var(--border)] bg-[var(--card)] px-2 text-xs font-semibold uppercase transition-colors hover:bg-[var(--muted)] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[var(--ring)]"
      >
        {SUPPORTED_LANGUAGES.map((lng) => (
          <option key={lng} value={lng}>
            {lng.toUpperCase()}
          </option>
        ))}
      </select>
      <Button
        type="button"
        variant="outline"
        size="icon"
        onClick={toggleTheme}
        aria-label={
          theme === 'dark' ? t('controls.themeLight') : t('controls.themeDark')
        }
      >
        {theme === 'dark' ? <Sun className="h-4 w-4" /> : <Moon className="h-4 w-4" />}
      </Button>
    </div>
  )

  return (
    <div className="grid min-h-screen bg-[var(--background)] lg:grid-cols-[minmax(0,1fr)_minmax(0,1.05fr)]">
      {/* Chap tomon: brend paneli (faqat katta ekranlarda, bezak uchun) */}
      <aside
        aria-hidden="true"
        className="relative hidden overflow-hidden bg-gradient-to-br from-[#1f3fbf] via-[#2f5bea] to-[#6a3de8] p-10 text-white lg:flex lg:flex-col lg:justify-between"
      >
        <div className="pointer-events-none absolute -right-24 -top-24 h-80 w-80 rounded-full bg-white/10 blur-2xl" />
        <div className="pointer-events-none absolute -bottom-32 -left-16 h-96 w-96 rounded-full bg-indigo-300/20 blur-3xl" />
        <div
          className="pointer-events-none absolute inset-0 opacity-[0.07]"
          style={{
            backgroundImage:
              'linear-gradient(white 1px, transparent 1px), linear-gradient(90deg, white 1px, transparent 1px)',
            backgroundSize: '32px 32px',
          }}
        />

        <div className="relative flex items-center gap-2.5 text-lg font-bold tracking-tight">
          <span className="flex h-10 w-10 items-center justify-center rounded-xl bg-white/15 ring-1 ring-white/25 backdrop-blur">
            A
          </span>
          {t('app.name')}
        </div>

        <div className="relative max-w-md">
          <h2 className="text-4xl font-bold leading-tight tracking-tight">
            {t('app.subtitle')}
          </h2>
          <div className="mt-10 grid gap-3">
            {(
              [
                [CalendarDays, 'nav.timetable'],
                [ClipboardCheck, 'nav.attendance'],
                [Megaphone, 'nav.announcements'],
              ] as const
            ).map(([Icon, key]) => (
              <div
                key={key}
                className="flex items-center gap-3 rounded-2xl bg-white/10 p-3 ring-1 ring-white/15 backdrop-blur"
              >
                <span className="flex h-10 w-10 items-center justify-center rounded-xl bg-white/15">
                  <Icon className="h-5 w-5" />
                </span>
                <span className="font-medium">{t(key)}</span>
              </div>
            ))}
          </div>
        </div>

        <p className="relative text-sm text-white/70">
          © {new Date().getFullYear()} {t('app.name')}
        </p>
      </aside>

      {/* O'ng tomon: kirish formasi */}
      <div className="flex min-h-screen flex-col px-4 py-6 sm:px-8">
        <div className="mx-auto flex w-full max-w-md items-center justify-between lg:max-w-none">
          <BrandMark name={t('app.name')} className="lg:invisible" />
          {controls}
        </div>

        <main className="animate-rise-in mx-auto flex w-full max-w-md flex-1 flex-col justify-center py-10">
          <Card className="p-2 sm:p-3">
            <CardHeader>
              <CardTitle className="text-2xl">{t('auth.title')}</CardTitle>
              <CardDescription>{t('auth.subtitle')}</CardDescription>
            </CardHeader>
            <CardContent>
              <form onSubmit={handleSubmit(onSubmit)} className="flex flex-col gap-4" noValidate>
                {bannerMessage && (
                  <div
                    role="alert"
                    className="animate-fade-in rounded-xl border border-red-200 bg-red-50 px-3.5 py-2.5 text-sm text-red-800 dark:border-red-900 dark:bg-red-950/60 dark:text-red-200"
                  >
                    {bannerMessage}
                  </div>
                )}

                <div className="flex flex-col gap-1.5">
                  <Label htmlFor="loginId">{t('auth.loginId')}</Label>
                  <Input
                    id="loginId"
                    autoComplete="username"
                    placeholder={t('auth.loginIdPlaceholder')}
                    aria-invalid={errors.loginId ? true : undefined}
                    className="h-11"
                    {...register('loginId')}
                  />
                  {errors.loginId && (
                    <p className="text-xs text-[var(--destructive)]">
                      {errors.loginId.message}
                    </p>
                  )}
                </div>

                <div className="flex flex-col gap-1.5">
                  <Label htmlFor="password">{t('auth.password')}</Label>
                  <Input
                    id="password"
                    type="password"
                    autoComplete="current-password"
                    aria-invalid={errors.password ? true : undefined}
                    className="h-11"
                    {...register('password')}
                  />
                  {errors.password && (
                    <p className="text-xs text-[var(--destructive)]">
                      {errors.password.message}
                    </p>
                  )}
                </div>

                <label className="flex w-fit cursor-pointer items-center gap-2 text-sm text-[var(--muted-foreground)]">
                  <input
                    type="checkbox"
                    className="h-4 w-4 cursor-pointer rounded border-[var(--border)] accent-[var(--primary)]"
                    {...register('remember')}
                  />
                  <span>{t('auth.rememberMe')}</span>
                </label>

                <Button type="submit" size="lg" disabled={isSubmitting} className="mt-1 w-full">
                  {isSubmitting && <Loader2 className="h-4 w-4 animate-spin" />}
                  {isSubmitting ? t('auth.submitting') : t('auth.submit')}
                </Button>
              </form>
            </CardContent>
          </Card>
        </main>

        <footer className="text-center text-xs text-[var(--muted-foreground)]">
          {t('app.name')} — {t('app.subtitle')}
        </footer>
      </div>
    </div>
  )
}
