import React from 'react'
import { Link } from 'react-router-dom'
import { ArrowRight, Upload, Languages, CheckCircle, BookOpen, Globe } from 'lucide-react'

const HomePage: React.FC = () => {
  return (
    <div className="container mx-auto px-4 py-8">
      {/* Hero Section */}
      <section className="text-center py-16">
        <div className="max-w-4xl mx-auto">
          <h1 className="text-5xl font-bold text-gray-900 mb-6">
            Educational Image Translation
          </h1>
          <p className="text-xl text-gray-600 mb-8 leading-relaxed">
            AI-powered translation of educational images with <strong>NCERT compliance</strong> and 
            <strong> Indic script support</strong>. Preserve geometry while translating content 
            across 22+ Indian languages.
          </p>
          
          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <Link
              to="/translate"
              className="btn-primary inline-flex items-center justify-center text-lg px-8 py-4"
            >
              Start Translating
              <ArrowRight className="ml-2 h-5 w-5" />
            </Link>
            
            <Link
              to="/about"
              className="btn-outline inline-flex items-center justify-center text-lg px-8 py-4"
            >
              Learn More
              <BookOpen className="ml-2 h-5 w-5" />
            </Link>
          </div>
        </div>
      </section>

      {/* Features Section */}
      <section className="py-16">
        <div className="max-w-6xl mx-auto">
          <h2 className="text-3xl font-bold text-center text-gray-900 mb-12">
            Why Choose Our Translation Platform?
          </h2>
          
          <div className="grid md:grid-cols-3 gap-8">
            <div className="card text-center">
              <div className="w-16 h-16 bg-blue-100 rounded-full flex items-center justify-center mx-auto mb-4">
                <CheckCircle className="h-8 w-8 text-blue-600" />
              </div>
              <h3 className="text-xl font-semibold mb-3">NCERT Compliant</h3>
              <p className="text-gray-600">
                100% accurate educational terminology following NCERT standards. 
                Protected terms are validated against official glossaries.
              </p>
            </div>
            
            <div className="card text-center">
              <div className="w-16 h-16 bg-green-100 rounded-full flex items-center justify-center mx-auto mb-4">
                <Globe className="h-8 w-8 text-green-600" />
              </div>
              <h3 className="text-xl font-semibold mb-3">Geometry Preserved</h3>
              <p className="text-gray-600">
                Mathematical diagrams, charts, and visual elements remain unchanged. 
                Only text is translated while preserving spatial relationships.
              </p>
            </div>
            
            <div className="card text-center">
              <div className="w-16 h-16 bg-purple-100 rounded-full flex items-center justify-center mx-auto mb-4">
                <Languages className="h-8 w-8 text-purple-600" />
              </div>
              <h3 className="text-xl font-semibold mb-3">22+ Indic Languages</h3>
              <p className="text-gray-600">
                Support for Hindi, Tamil, Telugu, Bengali, and 18+ other Indian languages 
                with proper script shaping and font rendering.
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* How It Works Section */}
      <section className="py-16 bg-white rounded-2xl">
        <div className="max-w-6xl mx-auto px-6">
          <h2 className="text-3xl font-bold text-center text-gray-900 mb-12">
            How It Works
          </h2>
          
          <div className="grid md:grid-cols-4 gap-8">
            <div className="text-center">
              <div className="w-12 h-12 bg-blue-600 text-white rounded-full flex items-center justify-center mx-auto mb-4 text-xl font-bold">
                1
              </div>
              <div className="w-16 h-16 bg-blue-100 rounded-full flex items-center justify-center mx-auto mb-4">
                <Upload className="h-8 w-8 text-blue-600" />
              </div>
              <h3 className="font-semibold mb-2">Upload Image</h3>
              <p className="text-sm text-gray-600">
                Upload your educational image (SVG, PNG, JPG, or PDF)
              </p>
            </div>
            
            <div className="text-center">
              <div className="w-12 h-12 bg-blue-600 text-white rounded-full flex items-center justify-center mx-auto mb-4 text-xl font-bold">
                2
              </div>
              <div className="w-16 h-16 bg-green-100 rounded-full flex items-center justify-center mx-auto mb-4">
                <Languages className="h-8 w-8 text-green-600" />
              </div>
              <h3 className="font-semibold mb-2">Select Languages</h3>
              <p className="text-sm text-gray-600">
                Choose source and target languages from 22+ supported options
              </p>
            </div>
            
            <div className="text-center">
              <div className="w-12 h-12 bg-blue-600 text-white rounded-full flex items-center justify-center mx-auto mb-4 text-xl font-bold">
                3
              </div>
              <div className="w-16 h-16 bg-purple-100 rounded-full flex items-center justify-center mx-auto mb-4">
                <CheckCircle className="h-8 w-8 text-purple-600" />
              </div>
              <h3 className="font-semibold mb-2">AI Translation</h3>
              <p className="text-sm text-gray-600">
                Our AI preserves geometry while translating text with NCERT compliance
              </p>
            </div>
            
            <div className="text-center">
              <div className="w-12 h-12 bg-blue-600 text-white rounded-full flex items-center justify-center mx-auto mb-4 text-xl font-bold">
                4
              </div>
              <div className="w-16 h-16 bg-amber-100 rounded-full flex items-center justify-center mx-auto mb-4">
                <ArrowRight className="h-8 w-8 text-amber-600" />
              </div>
              <h3 className="font-semibold mb-2">Download Result</h3>
              <p className="text-sm text-gray-600">
                Download your translated image with quality reports and metrics
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* Language Support Section */}
      <section className="py-16">
        <div className="max-w-6xl mx-auto">
          <h2 className="text-3xl font-bold text-center text-gray-900 mb-12">
            Supported Languages
          </h2>
          
          <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-6 gap-4">
            {[
              { code: 'hi', name: 'Hindi', script: 'हिंदी' },
              { code: 'ta', name: 'Tamil', script: 'தமிழ்' },
              { code: 'te', name: 'Telugu', script: 'తెలుగు' },
              { code: 'kn', name: 'Kannada', script: 'ಕನ್ನಡ' },
              { code: 'ml', name: 'Malayalam', script: 'മലയാളം' },
              { code: 'bn', name: 'Bengali', script: 'বাংলা' },
              { code: 'gu', name: 'Gujarati', script: 'ગુજરાતી' },
              { code: 'mr', name: 'Marathi', script: 'मराठी' },
              { code: 'pa', name: 'Punjabi', script: 'ਪੰਜਾਬੀ' },
              { code: 'or', name: 'Odia', script: 'ଓଡ଼ିଆ' },
              { code: 'as', name: 'Assamese', script: 'অসমীয়া' },
              { code: 'ur', name: 'Urdu', script: 'اردو' },
            ].map((lang) => (
              <div key={lang.code} className="card text-center p-4">
                <div className="text-2xl mb-2 font-semibold text-gray-800">
                  {lang.script}
                </div>
                <div className="text-sm text-gray-600">{lang.name}</div>
              </div>
            ))}
          </div>
          
          <div className="text-center mt-8">
            <p className="text-gray-600">
              More languages coming soon! All languages support proper script shaping and font rendering.
            </p>
          </div>
        </div>
      </section>

      {/* Quality Assurance Section */}
      <section className="py-16 bg-gradient-to-r from-blue-50 to-indigo-50 rounded-2xl">
        <div className="max-w-6xl mx-auto px-6">
          <h2 className="text-3xl font-bold text-center text-gray-900 mb-12">
            Quality Assurance
          </h2>
          
          <div className="grid md:grid-cols-2 gap-8">
            <div className="space-y-6">
              <div className="flex items-start space-x-4">
                <div className="w-8 h-8 bg-green-100 rounded-full flex items-center justify-center flex-shrink-0">
                  <CheckCircle className="h-5 w-5 text-green-600" />
                </div>
                <div>
                  <h3 className="font-semibold text-gray-900">NCERT Terminology Validation</h3>
                  <p className="text-gray-600">
                    Every protected educational term is validated against official NCERT glossaries 
                    to ensure 100% accuracy.
                  </p>
                </div>
              </div>
              
              <div className="flex items-start space-x-4">
                <div className="w-8 h-8 bg-green-100 rounded-full flex items-center justify-center flex-shrink-0">
                  <CheckCircle className="h-5 w-5 text-green-600" />
                </div>
                <div>
                  <h3 className="font-semibold text-gray-900">Geometry Preservation</h3>
                  <p className="text-gray-600">
                    Mathematical diagrams, charts, and spatial relationships are preserved 
                    with 99%+ accuracy using automated validation.
                  </p>
                </div>
              </div>
              
              <div className="flex items-start space-x-4">
                <div className="w-8 h-8 bg-green-100 rounded-full flex items-center justify-center flex-shrink-0">
                  <CheckCircle className="h-5 w-5 text-green-600" />
                </div>
                <div>
                  <h3 className="font-semibold text-gray-900">Script Rendering Validation</h3>
                  <p className="text-gray-600">
                    Indic script shaping, conjuncts, and font rendering are validated 
                    to ensure perfect display across all devices.
                  </p>
                </div>
              </div>
            </div>
            
            <div className="bg-white rounded-xl p-6 shadow-sm">
              <h3 className="font-semibold text-gray-900 mb-4">Quality Metrics</h3>
              <div className="space-y-4">
                <div className="flex justify-between items-center">
                  <span className="text-gray-600">NCERT Compliance</span>
                  <span className="font-semibold text-green-600">100%</span>
                </div>
                <div className="flex justify-between items-center">
                  <span className="text-gray-600">Geometry Preservation</span>
                  <span className="font-semibold text-green-600">99%+</span>
                </div>
                <div className="flex justify-between items-center">
                  <span className="text-gray-600">Translation Quality</span>
                  <span className="font-semibold text-green-600">95%+</span>
                </div>
                <div className="flex justify-between items-center">
                  <span className="text-gray-600">Processing Time</span>
                  <span className="font-semibold text-blue-600">&lt; 30s</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="py-16 text-center">
        <div className="max-w-4xl mx-auto">
          <h2 className="text-3xl font-bold text-gray-900 mb-6">
            Ready to Translate Your Educational Content?
          </h2>
          <p className="text-xl text-gray-600 mb-8">
            Join thousands of educators who trust our platform for accurate, 
            compliant educational content translation.
          </p>
          
          <Link
            to="/translate"
            className="btn-primary inline-flex items-center text-lg px-8 py-4"
          >
            Get Started Now
            <ArrowRight className="ml-2 h-5 w-5" />
          </Link>
        </div>
      </section>
    </div>
  )
}

export default HomePage
