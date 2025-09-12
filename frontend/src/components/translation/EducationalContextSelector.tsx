import React from 'react'
import { BookOpen, GraduationCap, Award } from 'lucide-react'

interface EducationalContext {
  subject: string
  gradeLevel: number
  curriculum: string
}

interface EducationalContextSelectorProps {
  value: EducationalContext
  onChange: (context: EducationalContext) => void
  disabled?: boolean
}

const SUBJECTS = [
  { value: 'math', label: 'Mathematics', icon: '📐' },
  { value: 'physics', label: 'Physics', icon: '⚛️' },
  { value: 'chemistry', label: 'Chemistry', icon: '🧪' },
  { value: 'biology', label: 'Biology', icon: '🔬' },
  { value: 'science', label: 'General Science', icon: '🔬' },
  { value: 'geography', label: 'Geography', icon: '🌍' },
  { value: 'history', label: 'History', icon: '📚' },
  { value: 'economics', label: 'Economics', icon: '📊' },
  { value: 'english', label: 'English', icon: '📖' },
  { value: 'hindi', label: 'Hindi', icon: '🇮🇳' },
  { value: 'other', label: 'Other', icon: '📋' }
]

const GRADE_LEVELS = Array.from({ length: 12 }, (_, i) => ({
  value: i + 1,
  label: `Grade ${i + 1}`,
  description: i < 5 ? 'Primary' : i < 8 ? 'Middle' : i < 10 ? 'Secondary' : 'Higher Secondary'
}))

const CURRICULA = [
  { value: 'NCERT', label: 'NCERT', description: 'National Council of Educational Research and Training' },
  { value: 'CBSE', label: 'CBSE', description: 'Central Board of Secondary Education' },
  { value: 'ICSE', label: 'ICSE', description: 'Indian Certificate of Secondary Education' },
  { value: 'State', label: 'State Board', description: 'State Board Curriculum' },
  { value: 'IB', label: 'IB', description: 'International Baccalaureate' },
  { value: 'Other', label: 'Other', description: 'Other Curriculum' }
]

export const EducationalContextSelector: React.FC<EducationalContextSelectorProps> = ({
  value,
  onChange,
  disabled = false
}) => {
  const updateContext = (field: keyof EducationalContext, newValue: any) => {
    onChange({
      ...value,
      [field]: newValue
    })
  }

  const selectedSubject = SUBJECTS.find(s => s.value === value.subject)
  const selectedGrade = GRADE_LEVELS.find(g => g.value === value.gradeLevel)
  const selectedCurriculum = CURRICULA.find(c => c.value === value.curriculum)

  return (
    <div className="educational-context space-y-4">
      {/* Subject Selection */}
      <div>
        <label className="label flex items-center">
          <BookOpen className="h-4 w-4 mr-2" />
          Subject
        </label>
        <select
          value={value.subject}
          onChange={(e) => updateContext('subject', e.target.value)}
          disabled={disabled}
          className="input-field"
        >
          {SUBJECTS.map((subject) => (
            <option key={subject.value} value={subject.value}>
              {subject.icon} {subject.label}
            </option>
          ))}
        </select>
        {selectedSubject && (
          <p className="text-xs text-gray-600 mt-1">
            Educational content related to {selectedSubject.label}
          </p>
        )}
      </div>

      {/* Grade Level Selection */}
      <div>
        <label className="label flex items-center">
          <GraduationCap className="h-4 w-4 mr-2" />
          Grade Level
        </label>
        <select
          value={value.gradeLevel}
          onChange={(e) => updateContext('gradeLevel', parseInt(e.target.value))}
          disabled={disabled}
          className="input-field"
        >
          {GRADE_LEVELS.map((grade) => (
            <option key={grade.value} value={grade.value}>
              {grade.label} ({grade.description})
            </option>
          ))}
        </select>
        {selectedGrade && (
          <p className="text-xs text-gray-600 mt-1">
            Appropriate for {selectedGrade.description} level students
          </p>
        )}
      </div>

      {/* Curriculum Selection */}
      <div>
        <label className="label flex items-center">
          <Award className="h-4 w-4 mr-2" />
          Curriculum
        </label>
        <select
          value={value.curriculum}
          onChange={(e) => updateContext('curriculum', e.target.value)}
          disabled={disabled}
          className="input-field"
        >
          {CURRICULA.map((curriculum) => (
            <option key={curriculum.value} value={curriculum.value}>
              {curriculum.label}
            </option>
          ))}
        </select>
        {selectedCurriculum && (
          <p className="text-xs text-gray-600 mt-1">
            {selectedCurriculum.description}
          </p>
        )}
      </div>

      {/* Context Summary */}
      <div className="bg-gray-50 rounded-lg p-3 border border-gray-200">
        <h4 className="text-sm font-medium text-gray-900 mb-2">Context Summary</h4>
        <div className="grid grid-cols-3 gap-2 text-xs">
          <div>
            <span className="text-gray-500">Subject:</span>
            <p className="font-medium">{selectedSubject?.icon} {selectedSubject?.label}</p>
          </div>
          <div>
            <span className="text-gray-500">Grade:</span>
            <p className="font-medium">{selectedGrade?.label}</p>
          </div>
          <div>
            <span className="text-gray-500">Board:</span>
            <p className="font-medium">{selectedCurriculum?.label}</p>
          </div>
        </div>
        
        {value.curriculum === 'NCERT' && (
          <div className="mt-2 p-2 bg-blue-50 rounded border border-blue-200">
            <p className="text-xs text-blue-800 flex items-center">
              <span className="ncert-badge mr-2">NCERT</span>
              Strict terminology compliance enabled
            </p>
          </div>
        )}
      </div>
    </div>
  )
}
