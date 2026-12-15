import i18n from 'i18next'
import { initReactI18next } from 'react-i18next'

import enCommon from './locales/en/common.json'
import jaCommon from './locales/ja/common.json'
import ruCommon from './locales/ru/common.json'
import uzCommon from './locales/uz/common.json'

export const SUPPORTED_LANGUAGES = ['uz', 'en', 'ru', 'ja'] as const
export type SupportedLanguage = (typeof SUPPORTED_LANGUAGES)[number]

const LANG_STORAGE_KEY = 'asynex_web_language'

function getInitialLanguage(): SupportedLanguage {
  if (typeof window === 'undefined') return 'uz'
  const stored = window.localStorage.getItem(LANG_STORAGE_KEY)
  if (
    stored === 'uz' ||
    stored === 'en' ||
    stored === 'ru' ||
    stored === 'ja'
  ) {
    return stored
  }
  return 'uz'
}

i18n.use(initReactI18next).init({
  resources: {
    uz: { common: uzCommon },
    en: { common: enCommon },
    ru: { common: ruCommon },
    ja: { common: jaCommon },
  },
  lng: getInitialLanguage(),
  fallbackLng: 'en',
  defaultNS: 'common',
  interpolation: {
    escapeValue: false,
  },
})

i18n.on('languageChanged', (lng) => {
  if (typeof window !== 'undefined') {
    window.localStorage.setItem(LANG_STORAGE_KEY, lng)
  }
})

export default i18n
