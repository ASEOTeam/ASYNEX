
import { useState, type ReactNode } from "react"
import { QueryClient, QueryClientProvider } from "@tanstack/react-query"
import { ThemeProvider } from "next-themes"
import { AuthProvider } from "@/features/auth/context/AuthProvider"

import { Toaster } from "@/components/ui/sonner"

type AppProvidersProps = {
    children: ReactNode
}

export function AppProviders({ children }: AppProvidersProps) {
    const [queryClient] = useState(
        () =>
            new QueryClient({
                defaultOptions: {
                    queries: {
                        staleTime: 30_000,
                        retry: 1,
                        refetchOnWindowFocus: false,
                    },
                    mutations: {
                        retry: false,
                    },
                },
            }),
    )

    return (

        <ThemeProvider
            attribute="class"
            defaultTheme="dark"
            enableSystem={false}
            storageKey="asynex-theme"
        >
            <QueryClientProvider client={queryClient}>
                <AuthProvider>{children}</AuthProvider>
                <Toaster position="top-right" richColors />
            </QueryClientProvider>
        </ThemeProvider>
    )
}
