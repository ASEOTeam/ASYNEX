
import i18n from "i18next"
import { initReactI18next } from "react-i18next"

import uz from "./locales/uz/common.json"
import ru from "./locales/ru/common.json"
import en from "./locales/en/common.json"
import ja from "./locales/ja/common.json"

const savedLanguage = localStorage.getItem("asynex-language")

i18n.use(initReactI18next).init({
  resources: {
    uz: { common: uz },
    ru: { common: ru },
    en: { common: en },
    ja: { common: ja },
  },

  lng: savedLanguage || "uz",
  fallbackLng: "uz",
  supportedLngs: ["uz", "ru", "en", "ja"],

  defaultNS: "common",
  ns: ["common"],

  interpolation: {
    escapeValue: false,
  },

  react: {
    useSuspense: false,
  },
})

i18n.on("languageChanged", (language) => {
  localStorage.setItem("asynex-language", language)
  document.documentElement.lang = language
})

document.documentElement.lang = i18n.resolvedLanguage ?? i18n.language

export default i18n
