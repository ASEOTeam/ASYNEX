import type { ReactNode } from "react"

import { DashboardHeader } from "./DashboardHeader"
import { DashboardSidebar } from "./DashboardSidebar"

interface DashboardLayoutProps {
    children: ReactNode
    onLogout?: () => void | Promise<void>
}

export function DashboardLayout({ children, onLogout }: DashboardLayoutProps) {
    return (
        <div className="flex h-dvh bg-[#f7f7f7] text-neutral-950 dark:bg-login-form dark:text-neutral-100">
            <DashboardSidebar onLogout={onLogout} />

            <div className="mt-2 flex min-w-0 flex-1 flex-col overflow-hidden rounded-tl-[22px] border-l border-t border-neutral-200/80 bg-white shadow-[-1px_0_4px_rgba(0,0,0,0.03)] sm:mt-4 dark:border-neutral-800 dark:bg-neutral-900">
                <DashboardHeader />

                <main id="main-content" className="min-h-0 flex-1 overflow-y-auto">
                    {children}
                </main>
            </div>
        </div>
    )
}