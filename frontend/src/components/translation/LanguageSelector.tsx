import React from 'react'
import { ChevronDown } from 'lucide-react'

interface Language {
  code: string
  name: string
  nativeName: string
  flag: string
}

const SUPPORTED_LANGUAGES: Language[] = [
  { code: 'en', name: 'English', nativeName: 'English', flag: '🇺🇸' },
  { code: 'hi', name: 'Hindi', nativeName: 'हिंदी', flag: '🇮🇳' },
  { code: 'ta', name: 'Tamil', nativeName: 'தமிழ்', flag: '🇮🇳' },
  { code: 'te', name: 'Telugu', nativeName: 'తెలుగు', flag: '🇮🇳' },
  { code: 'kn', name: 'Kannada', nativeName: 'ಕನ್ನಡ', flag: '🇮🇳' },
  { code: 'ml', name: 'Malayalam', nativeName: 'മലയാളം', flag: '🇮🇳' },
  { code: 'bn', name: 'Bengali', nativeName: 'বাংলা', flag: '🇮🇳' },
  { code: 'gu', name: 'Gujarati', nativeName: 'ગુજરાતી', flag: '🇮🇳' },
  { code: 'mr', name: 'Marathi', nativeName: 'मराठी', flag: '🇮🇳' },
  { code: 'pa', name: 'Punjabi', nativeName: 'ਪੰਜਾਬੀ', flag: '🇮🇳' },
  { code: 'or', name: 'Odia', nativeName: 'ଓଡ଼ିଆ', flag: '🇮🇳' },
  { code: 'as', name: 'Assamese', nativeName: 'অসমীয়া', flag: '🇮🇳' },
  { code: 'ur', name: 'Urdu', nativeName: 'اردو', flag: '🇵🇰' },
  { code: 'sa', name: 'Sanskrit', nativeName: 'संस्कृतम्', flag: '🇮🇳' },
]

interface LanguageSelectorProps {
  label: string
  value: string
  onChange: (languageCode: string) => void
  disabled?: boolean
  excludeLanguages?: string[]
}

export const LanguageSelector: React.FC<LanguageSelectorProps> = ({
  label,
  value,
  onChange,
  disabled = false,
  excludeLanguages = []
}) => {
  const availableLanguages = SUPPORTED_LANGUAGES.filter(
    lang => !excludeLanguages.includes(lang.code)
  )
  
  const selectedLanguage = availableLanguages.find(lang => lang.code === value)

  return (
    <div className="space-y-2">
      <label className="label">{label}</label>
      
      <div className="relative">
        <select
          value={value}
          onChange={(e) => onChange(e.target.value)}
          disabled={disabled}
          className="language-selector w-full appearance-none"
        >
          {availableLanguages.map((language) => (
            <option key={language.code} value={language.code}>
              {language.flag} {language.name} ({language.nativeName})
            </option>
          ))}
        </select>
        
        <ChevronDown className="absolute right-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-400 pointer-events-none" />
      </div>
      
      {selectedLanguage && (
        <div className="text-xs text-gray-500 flex items-center space-x-1">
          <span>{selectedLanguage.flag}</span>
          <span>Selected: {selectedLanguage.nativeName}</span>
        </div>
      )}
    </div>
  )
}
