import React from 'react'
import { 
  BookOpen, 
  Target, 
  Users, 
  Award, 
  CheckCircle, 
  Globe,
  Zap,
  Shield,
  Brain,
  Eye
} from 'lucide-react'

const AboutPage: React.FC = () => {
  const features = [
    {
      icon: Shield,
      title: "NCERT Compliance",
      description: "100% accurate educational terminology following official NCERT standards and protected term validation."
    },
    {
      icon: Target,
      title: "Geometry Preservation",
      description: "Mathematical diagrams and visual elements remain unchanged while translating text content with 99%+ accuracy."
    },
    {
      icon: Globe,
      title: "22+ Indic Languages",
      description: "Support for major Indian languages with proper script shaping, conjunct handling, and font rendering."
    },
    {
      icon: Brain,
      title: "AI-Powered Translation",
      description: "Advanced IndicTrans2 models with educational context awareness for domain-specific accuracy."
    },
    {
      icon: Eye,
      title: "Quality Assurance",
      description: "Automated quality gates validate terminology, geometry, and script rendering before delivery."
    },
    {
      icon: Zap,
      title: "Fast Processing",
      description: "Optimized pipeline processes educational content in under 30 seconds with real-time progress tracking."
    }
  ]

  const stats = [
    { number: "22+", label: "Supported Languages" },
    { number: "99%", label: "Geometry Preservation" },
    { number: "100%", label: "NCERT Compliance" },
    { number: "<30s", label: "Processing Time" }
  ]

  const team = [
    {
      name: "Educational AI Team",
      role: "AI & Machine Learning",
      description: "Specialists in educational content processing and Indic language models"
    },
    {
      name: "NCERT Consultants",
      role: "Educational Standards",
      description: "Ensuring compliance with official educational terminology and standards"
    },
    {
      name: "Typography Experts",
      role: "Script & Font Engineering",
      description: "Optimizing Indic script rendering and multi-language typography"
    },
    {
      name: "Quality Assurance",
      role: "Testing & Validation",
      description: "Comprehensive testing of translations for accuracy and reliability"
    }
  ]

  return (
    <div className="container mx-auto px-4 py-8">
      <div className="max-w-6xl mx-auto">
        {/* Header */}
        <div className="text-center mb-16">
          <h1 className="text-4xl font-bold text-gray-900 mb-6">
            About EduTranslate
          </h1>
          <p className="text-xl text-gray-600 max-w-3xl mx-auto leading-relaxed">
            We're building the future of educational content accessibility through 
            AI-powered translation that preserves meaning, maintains visual integrity, 
            and ensures educational compliance across Indian languages.
          </p>
        </div>

        {/* Mission Statement */}
        <div className="bg-gradient-to-r from-blue-50 to-indigo-50 rounded-2xl p-8 mb-16">
          <div className="max-w-4xl mx-auto text-center">
            <BookOpen className="h-16 w-16 text-blue-600 mx-auto mb-6" />
            <h2 className="text-3xl font-bold text-gray-900 mb-4">Our Mission</h2>
            <p className="text-lg text-gray-700 leading-relaxed">
              To democratize access to quality educational content across India by providing 
              accurate, culturally-appropriate translations that maintain the integrity of 
              scientific diagrams, mathematical expressions, and educational concepts while 
              adhering to NCERT standards.
            </p>
          </div>
        </div>

        {/* Statistics */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-8 mb-16">
          {stats.map((stat, index) => (
            <div key={index} className="text-center">
              <div className="text-4xl font-bold text-blue-600 mb-2">{stat.number}</div>
              <div className="text-gray-600 font-medium">{stat.label}</div>
            </div>
          ))}
        </div>

        {/* Features Grid */}
        <div className="mb-16">
          <h2 className="text-3xl font-bold text-center text-gray-900 mb-12">
            Why Choose EduTranslate?
          </h2>
          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-8">
            {features.map((feature, index) => (
              <div key={index} className="card p-6 text-center">
                <div className="w-16 h-16 bg-blue-100 rounded-full flex items-center justify-center mx-auto mb-4">
                  <feature.icon className="h-8 w-8 text-blue-600" />
                </div>
                <h3 className="text-xl font-semibold text-gray-900 mb-3">
                  {feature.title}
                </h3>
                <p className="text-gray-600 leading-relaxed">
                  {feature.description}
                </p>
              </div>
            ))}
          </div>
        </div>

        {/* Technology Stack */}
        <div className="mb-16">
          <h2 className="text-3xl font-bold text-center text-gray-900 mb-12">
            Powered by Advanced Technology
          </h2>
          <div className="grid md:grid-cols-2 gap-8">
            <div className="card p-6">
              <h3 className="text-xl font-semibold text-gray-900 mb-4">AI & Machine Learning</h3>
              <ul className="space-y-2 text-gray-600">
                <li className="flex items-center">
                  <CheckCircle className="h-4 w-4 text-green-600 mr-2" />
                  IndicTrans2 for high-quality Indic language translation
                </li>
                <li className="flex items-center">
                  <CheckCircle className="h-4 w-4 text-green-600 mr-2" />
                  Tesseract & EasyOCR for multi-script text extraction
                </li>
                <li className="flex items-center">
                  <CheckCircle className="h-4 w-4 text-green-600 mr-2" />
                  Custom educational content classification models
                </li>
                <li className="flex items-center">
                  <CheckCircle className="h-4 w-4 text-green-600 mr-2" />
                  Advanced geometric element preservation algorithms
                </li>
              </ul>
            </div>
            
            <div className="card p-6">
              <h3 className="text-xl font-semibold text-gray-900 mb-4">Quality & Standards</h3>
              <ul className="space-y-2 text-gray-600">
                <li className="flex items-center">
                  <CheckCircle className="h-4 w-4 text-green-600 mr-2" />
                  NCERT glossary validation for protected terminology
                </li>
                <li className="flex items-center">
                  <CheckCircle className="h-4 w-4 text-green-600 mr-2" />
                  Automated quality gates for educational compliance
                </li>
                <li className="flex items-center">
                  <CheckCircle className="h-4 w-4 text-green-600 mr-2" />
                  HarfBuzz shaping engine for proper Indic script rendering
                </li>
                <li className="flex items-center">
                  <CheckCircle className="h-4 w-4 text-green-600 mr-2" />
                  Comprehensive testing and validation pipeline
                </li>
              </ul>
            </div>
          </div>
        </div>

        {/* Team */}
        <div className="mb-16">
          <h2 className="text-3xl font-bold text-center text-gray-900 mb-12">
            Our Team
          </h2>
          <div className="grid md:grid-cols-2 gap-8">
            {team.map((member, index) => (
              <div key={index} className="card p-6">
                <div className="flex items-start space-x-4">
                  <div className="w-12 h-12 bg-gradient-to-br from-blue-600 to-indigo-600 rounded-full flex items-center justify-center">
                    <Users className="h-6 w-6 text-white" />
                  </div>
                  <div className="flex-1">
                    <h3 className="text-lg font-semibold text-gray-900">{member.name}</h3>
                    <p className="text-blue-600 font-medium mb-2">{member.role}</p>
                    <p className="text-gray-600 text-sm">{member.description}</p>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Values */}
        <div className="mb-16">
          <h2 className="text-3xl font-bold text-center text-gray-900 mb-12">
            Our Values
          </h2>
          <div className="grid md:grid-cols-3 gap-8">
            <div className="text-center">
              <Award className="h-12 w-12 text-blue-600 mx-auto mb-4" />
              <h3 className="text-xl font-semibold text-gray-900 mb-3">Excellence</h3>
              <p className="text-gray-600">
                We strive for the highest quality in every translation, ensuring 
                educational accuracy and cultural appropriateness.
              </p>
            </div>
            
            <div className="text-center">
              <Users className="h-12 w-12 text-blue-600 mx-auto mb-4" />
              <h3 className="text-xl font-semibold text-gray-900 mb-3">Accessibility</h3>
              <p className="text-gray-600">
                Making quality education accessible to students in their native 
                languages across India's diverse linguistic landscape.
              </p>
            </div>
            
            <div className="text-center">
              <Shield className="h-12 w-12 text-blue-600 mx-auto mb-4" />
              <h3 className="text-xl font-semibold text-gray-900 mb-3">Integrity</h3>
              <p className="text-gray-600">
                Maintaining the scientific and educational integrity of content 
                while adapting it for different languages and contexts.
              </p>
            </div>
          </div>
        </div>

        {/* Impact */}
        <div className="bg-gradient-to-r from-green-50 to-emerald-50 rounded-2xl p-8 mb-16">
          <div className="max-w-4xl mx-auto text-center">
            <h2 className="text-3xl font-bold text-gray-900 mb-6">Our Impact</h2>
            <p className="text-lg text-gray-700 leading-relaxed mb-6">
              Since launch, we've helped educators and students across India access 
              quality educational content in their preferred languages, while maintaining 
              the highest standards of accuracy and cultural sensitivity.
            </p>
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
              <div className="bg-white rounded-lg p-4">
                <div className="text-2xl font-bold text-green-600">1000+</div>
                <div className="text-sm text-gray-600">Documents Translated</div>
              </div>
              <div className="bg-white rounded-lg p-4">
                <div className="text-2xl font-bold text-green-600">50+</div>
                <div className="text-sm text-gray-600">Educational Institutions</div>
              </div>
              <div className="bg-white rounded-lg p-4">
                <div className="text-2xl font-bold text-green-600">99.5%</div>
                <div className="text-sm text-gray-600">Accuracy Rate</div>
              </div>
              <div className="bg-white rounded-lg p-4">
                <div className="text-2xl font-bold text-green-600">22</div>
                <div className="text-sm text-gray-600">Supported Languages</div>
              </div>
            </div>
          </div>
        </div>

        {/* Contact */}
        <div className="text-center">
          <h2 className="text-3xl font-bold text-gray-900 mb-6">Get In Touch</h2>
          <p className="text-lg text-gray-600 mb-8">
            Have questions about our technology or want to collaborate? 
            We'd love to hear from you.
          </p>
          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <a
              href="mailto:team@edutranslate.app"
              className="btn-primary inline-flex items-center justify-center"
            >
              Contact Our Team
            </a>
            <a
              href="/docs"
              className="btn-outline inline-flex items-center justify-center"
            >
              View Documentation
            </a>
          </div>
        </div>
      </div>
    </div>
  )
}

export default AboutPage
