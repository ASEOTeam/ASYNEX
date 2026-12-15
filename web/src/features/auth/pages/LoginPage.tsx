import { zodResolver } from '@hookform/resolvers/zod'
import { GraduationCap, Moon, Sun } from 'lucide-react'
import { useMemo, useState } from 'react'
import { useForm } from 'react-hook-form'
import { useTranslation } from 'react-i18next'
import { Navigate, useNavigate } from 'react-router-dom'
import { z } from 'zod'

import { ApiError } from '@/api/client'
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

  return (
    <div className="flex min-h-screen flex-col justify-between bg-[var(--background)] px-4 py-6">
      <div className="mx-auto flex w-full max-w-md items-center justify-between">
        <div className="flex items-center gap-2 font-semibold">
          <GraduationCap className="h-6 w-6 text-[var(--primary)]" />
          <span>{t('app.name')}</span>
        </div>
        <div className="flex items-center gap-2">
          <select
            aria-label={t('controls.language')}
            value={i18n.language}
            onChange={(e) => void i18n.changeLanguage(e.target.value)}
            className="h-9 rounded-lg border border-[var(--border)] bg-[var(--card)] px-2 text-xs font-medium uppercase"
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
            {theme === 'dark' ? (
              <Sun className="h-4 w-4" />
            ) : (
              <Moon className="h-4 w-4" />
            )}
          </Button>
        </div>
      </div>

      <main className="mx-auto my-8 w-full max-w-md">
        <Card>
          <CardHeader>
            <CardTitle className="text-xl">{t('auth.title')}</CardTitle>
            <CardDescription>{t('auth.subtitle')}</CardDescription>
          </CardHeader>
          <CardContent>
            <form onSubmit={handleSubmit(onSubmit)} className="flex flex-col gap-4" noValidate>
              {bannerMessage && (
                <div
                  role="alert"
                  className="rounded-lg border border-red-300 bg-red-50 px-3 py-2 text-sm text-red-800 dark:border-red-900 dark:bg-red-950/60 dark:text-red-200"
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
                  {...register('password')}
                />
                {errors.password && (
                  <p className="text-xs text-[var(--destructive)]">
                    {errors.password.message}
                  </p>
                )}
              </div>

              <label className="flex items-center gap-2 text-sm text-[var(--muted-foreground)]">
                <input
                  type="checkbox"
                  className="h-4 w-4 rounded border-[var(--border)]"
                  {...register('remember')}
                />
                <span>{t('auth.rememberMe')}</span>
              </label>

              <Button type="submit" disabled={isSubmitting} className="w-full">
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
  )
}
