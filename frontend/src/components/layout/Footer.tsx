import React from 'react'
import { Link } from 'react-router-dom'
import { 
  Globe, 
  Heart, 
  Github, 
  Mail, 
  Shield, 
  Zap,
  BookOpen,
  Users
} from 'lucide-react'

export const Footer: React.FC = () => {
  const currentYear = new Date().getFullYear()

  const quickLinks = [
    { name: 'Home', href: '/' },
    { name: 'Translate', href: '/translate' },
    { name: 'About', href: '/about' },
    { name: 'History', href: '/history' }
  ]

  const features = [
    { name: 'NCERT Compliance', href: '/features/ncert' },
    { name: 'Geometry Preservation', href: '/features/geometry' },
    { name: 'Quality Gates', href: '/features/quality' },
    { name: 'Indic Scripts', href: '/features/scripts' }
  ]

  const resources = [
    { name: 'Documentation', href: '/docs' },
    { name: 'API Reference', href: '/api-docs' },
    { name: 'Glossary', href: '/glossary' },
    { name: 'Support', href: '/support' }
  ]

  const legal = [
    { name: 'Privacy Policy', href: '/privacy' },
    { name: 'Terms of Service', href: '/terms' },
    { name: 'Cookie Policy', href: '/cookies' },
    { name: 'License', href: '/license' }
  ]

  return (
    <footer className="bg-gray-50 border-t border-gray-200">
      {/* Main Footer Content */}
      <div className="container mx-auto px-4 py-12">
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-8">
          {/* Brand Section */}
          <div className="lg:col-span-2">
            <div className="flex items-center space-x-2 mb-4">
              <div className="w-8 h-8 bg-gradient-to-br from-blue-600 to-indigo-600 rounded-lg flex items-center justify-center">
                <Globe className="h-5 w-5 text-white" />
              </div>
              <div className="flex flex-col">
                <span className="font-bold text-gray-900 text-lg leading-none">
                  EduTranslate
                </span>
                <span className="text-xs text-gray-500 leading-none">
                  Educational Image Translation
                </span>
              </div>
            </div>
            
            <p className="text-gray-600 text-sm mb-4 max-w-md">
              AI-powered educational image translation with NCERT compliance and 
              geometry preservation. Supporting 22+ Indian languages with proper 
              script shaping and educational accuracy.
            </p>
            
            <div className="flex items-center space-x-4">
              <div className="flex items-center space-x-2 text-sm text-gray-600">
                <Shield className="h-4 w-4 text-green-600" />
                <span>NCERT Compliant</span>
              </div>
              
              <div className="flex items-center space-x-2 text-sm text-gray-600">
                <Zap className="h-4 w-4 text-blue-600" />
                <span>Geometry Preserved</span>
              </div>
            </div>
          </div>

          {/* Quick Links */}
          <div>
            <h3 className="font-semibold text-gray-900 mb-4">Quick Links</h3>
            <ul className="space-y-2">
              {quickLinks.map((link) => (
                <li key={link.name}>
                  <Link
                    to={link.href}
                    className="text-gray-600 hover:text-blue-600 text-sm transition-colors duration-200"
                  >
                    {link.name}
                  </Link>
                </li>
              ))}
            </ul>
          </div>

          {/* Features */}
          <div>
            <h3 className="font-semibold text-gray-900 mb-4">Features</h3>
            <ul className="space-y-2">
              {features.map((feature) => (
                <li key={feature.name}>
                  <Link
                    to={feature.href}
                    className="text-gray-600 hover:text-blue-600 text-sm transition-colors duration-200"
                  >
                    {feature.name}
                  </Link>
                </li>
              ))}
            </ul>
          </div>

          {/* Resources */}
          <div>
            <h3 className="font-semibold text-gray-900 mb-4">Resources</h3>
            <ul className="space-y-2">
              {resources.map((resource) => (
                <li key={resource.name}>
                  <Link
                    to={resource.href}
                    className="text-gray-600 hover:text-blue-600 text-sm transition-colors duration-200"
                  >
                    {resource.name}
                  </Link>
                </li>
              ))}
            </ul>
          </div>
        </div>
      </div>

      {/* Language Support Section */}
      <div className="border-t border-gray-200 bg-gray-100">
        <div className="container mx-auto px-4 py-6">
          <div className="text-center">
            <h4 className="font-medium text-gray-900 mb-3 flex items-center justify-center">
              <BookOpen className="h-4 w-4 mr-2" />
              Supported Languages & Scripts
            </h4>
            <div className="flex flex-wrap justify-center gap-3 text-sm">
              {[
                { name: 'हिंदी', code: 'Hindi' },
                { name: 'தமிழ்', code: 'Tamil' },
                { name: 'తెలుగు', code: 'Telugu' },
                { name: 'ಕನ್ನಡ', code: 'Kannada' },
                { name: 'മലയാളം', code: 'Malayalam' },
                { name: 'বাংলা', code: 'Bengali' },
                { name: 'ગુજરાતી', code: 'Gujarati' },
                { name: 'मराठी', code: 'Marathi' }
              ].map((lang) => (
                <span
                  key={lang.code}
                  className="px-2 py-1 bg-white rounded text-gray-700 border border-gray-200"
                >
                  {lang.name}
                </span>
              ))}
              <span className="px-2 py-1 bg-blue-50 rounded text-blue-700 border border-blue-200">
                +14 more
              </span>
            </div>
          </div>
        </div>
      </div>

      {/* Bottom Bar */}
      <div className="border-t border-gray-200 bg-white">
        <div className="container mx-auto px-4 py-4">
          <div className="flex flex-col md:flex-row justify-between items-center space-y-4 md:space-y-0">
            {/* Copyright */}
            <div className="flex items-center space-x-2 text-sm text-gray-600">
              <span>© {currentYear} EduTranslate.</span>
              <span>Made with</span>
              <Heart className="h-4 w-4 text-red-500" />
              <span>for education.</span>
            </div>

            {/* Legal Links */}
            <div className="flex items-center space-x-6">
              {legal.map((item) => (
                <Link
                  key={item.name}
                  to={item.href}
                  className="text-gray-600 hover:text-blue-600 text-sm transition-colors duration-200"
                >
                  {item.name}
                </Link>
              ))}
            </div>

            {/* Social Links */}
            <div className="flex items-center space-x-4">
              <a
                href="https://github.com/educational-translation"
                target="_blank"
                rel="noopener noreferrer"
                className="text-gray-600 hover:text-gray-900 transition-colors duration-200"
                aria-label="GitHub"
              >
                <Github className="h-5 w-5" />
              </a>
              
              <a
                href="mailto:support@edutranslate.app"
                className="text-gray-600 hover:text-gray-900 transition-colors duration-200"
                aria-label="Email"
              >
                <Mail className="h-5 w-5" />
              </a>
              
              <div className="flex items-center space-x-1 text-gray-600">
                <Users className="h-4 w-4" />
                <span className="text-xs">Serving educators worldwide</span>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Attribution */}
      <div className="bg-gray-900 text-gray-400 text-xs text-center py-2">
        <div className="container mx-auto px-4">
          <p>
            Powered by IndicTrans2, Tesseract OCR, and advanced AI • 
            Built with accessibility and educational standards in mind • 
            NCERT terminology validated
          </p>
        </div>
      </div>
    </footer>
  )
}
