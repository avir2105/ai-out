import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useApp } from '../context/AppContext'
import { Sparkles, ArrowLeft, Loader } from 'lucide-react'
import { apiService } from '../services/api'

const OnboardingProfile = () => {
  const navigate = useNavigate()
  const { user, login } = useApp()
  const [formData, setFormData] = useState({
    name: '',
    age: '',
    bodyType: '',
    skinTone: '',
    preferredStyles: []
  })
  const [isSubmitting, setIsSubmitting] = useState(false)
  const [error, setError] = useState(null)

  const bodyTypes = ['Slim', 'Athletic', 'Average', 'Curvy', 'Plus Size']
  const skinTones = ['Fair', 'Light', 'Medium', 'Tan', 'Deep']
  const styles = ['Casual', 'Formal', 'Sporty', 'Bohemian', 'Streetwear', 'Vintage', 'Minimalist', 'Elegant']

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value
    })
  }

  const toggleStyle = (style) => {
    setFormData((prev) => ({
      ...prev,
      preferredStyles: prev.preferredStyles.includes(style)
        ? prev.preferredStyles.filter((s) => s !== style)
        : [...prev.preferredStyles, style]
    }))
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (!formData.name || !formData.age) return

    setIsSubmitting(true)
    setError(null)

    try {
      // Prepare user data for backend
      const userData = {
        ...user,
        name: formData.name,
        age: parseInt(formData.age),
        body_type: formData.bodyType,
        skin_tone: formData.skinTone,
        preferred_styles: formData.preferredStyles
      }

      // Create user in backend
      const response = await apiService.createUser(userData)
      
      // Update local state with backend response
      login({
        ...userData,
        userId: response.user_id,
        createdAt: response.created_at
      })
      
      navigate('/dashboard')
    } catch (error) {
      console.error('Error creating user:', error)
      setError(error.message)
    } finally {
      setIsSubmitting(false)
    }
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-purple-50 via-pink-50 to-blue-50 flex items-center justify-center p-4 py-12">
      <div className="max-w-3xl w-full bg-white rounded-3xl shadow-2xl p-8 md:p-12 animate-fade-in">
        {/* Header */}
        <div className="flex items-center mb-8">
          <button
            onClick={() => navigate('/onboarding/gender')}
            className="p-2 rounded-lg hover:bg-gray-100 transition-colors"
          >
            <ArrowLeft className="w-6 h-6 text-gray-600" />
          </button>
          <div className="flex-1 text-center">
            <div className="w-16 h-16 gradient-primary rounded-2xl flex items-center justify-center mx-auto mb-4">
              <Sparkles className="w-10 h-10 text-white" />
            </div>
            <h1 className="text-4xl font-bold">
              <span className="bg-gradient-to-r from-purple-600 to-pink-600 bg-clip-text text-transparent">
                Complete Your Profile
              </span>
            </h1>
          </div>
        </div>

        {/* Progress Indicator */}
        <div className="flex items-center justify-center mb-8">
          <div className="flex items-center space-x-2">
            <div className="w-3 h-3 rounded-full bg-gradient-to-r from-purple-600 to-pink-600"></div>
            <div className="w-20 h-1 bg-gradient-to-r from-purple-600 to-pink-600"></div>
            <div className="w-3 h-3 rounded-full bg-gradient-to-r from-purple-600 to-pink-600"></div>
          </div>
          <span className="ml-4 text-sm text-gray-500">Step 2 of 2</span>
        </div>

        {/* Form */}
        <form onSubmit={handleSubmit} className="space-y-6">
          {/* Name & Age */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div>
              <label className="block text-sm font-semibold text-gray-700 mb-2">
                Name <span className="text-red-500">*</span>
              </label>
              <input
                type="text"
                name="name"
                value={formData.name}
                onChange={handleChange}
                required
                className="w-full px-4 py-3 rounded-xl border-2 border-gray-200 focus:border-purple-600 focus:outline-none transition-colors"
                placeholder="Enter your name"
              />
            </div>
            <div>
              <label className="block text-sm font-semibold text-gray-700 mb-2">
                Age <span className="text-red-500">*</span>
              </label>
              <input
                type="number"
                name="age"
                value={formData.age}
                onChange={handleChange}
                required
                min="13"
                max="100"
                className="w-full px-4 py-3 rounded-xl border-2 border-gray-200 focus:border-purple-600 focus:outline-none transition-colors"
                placeholder="Enter your age"
              />
            </div>
          </div>

          {/* Body Type */}
          <div>
            <label className="block text-sm font-semibold text-gray-700 mb-2">Body Type (Optional)</label>
            <select
              name="bodyType"
              value={formData.bodyType}
              onChange={handleChange}
              className="w-full px-4 py-3 rounded-xl border-2 border-gray-200 focus:border-purple-600 focus:outline-none transition-colors"
            >
              <option value="">Select body type</option>
              {bodyTypes.map((type) => (
                <option key={type} value={type}>
                  {type}
                </option>
              ))}
            </select>
          </div>

          {/* Skin Tone */}
          <div>
            <label className="block text-sm font-semibold text-gray-700 mb-2">Skin Tone (Optional)</label>
            <select
              name="skinTone"
              value={formData.skinTone}
              onChange={handleChange}
              className="w-full px-4 py-3 rounded-xl border-2 border-gray-200 focus:border-purple-600 focus:outline-none transition-colors"
            >
              <option value="">Select skin tone</option>
              {skinTones.map((tone) => (
                <option key={tone} value={tone}>
                  {tone}
                </option>
              ))}
            </select>
          </div>

          {/* Preferred Styles */}
          <div>
            <label className="block text-sm font-semibold text-gray-700 mb-3">
              Preferred Styles (Optional - Select multiple)
            </label>
            <div className="flex flex-wrap gap-3">
              {styles.map((style) => (
                <button
                  key={style}
                  type="button"
                  onClick={() => toggleStyle(style)}
                  className={`px-6 py-3 rounded-full font-medium transition-all ${
                    formData.preferredStyles.includes(style)
                      ? 'bg-gradient-to-r from-purple-600 to-pink-600 text-white shadow-lg'
                      : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                  }`}
                >
                  {style}
                </button>
              ))}
            </div>
          </div>

          {/* Error Message */}
          {error && (
            <div className="bg-red-50 border-2 border-red-200 rounded-xl p-4 text-red-600">
              <p className="font-semibold">Error: {error}</p>
            </div>
          )}

          {/* Submit Button */}
          <button
            type="submit"
            disabled={isSubmitting}
            className="w-full py-4 rounded-xl gradient-primary text-white text-lg font-bold shadow-lg hover:shadow-xl transform hover:scale-105 transition-all disabled:opacity-50 disabled:cursor-not-allowed disabled:transform-none flex items-center justify-center space-x-2"
          >
            {isSubmitting ? (
              <>
                <Loader className="w-6 h-6 animate-spin" />
                <span>Creating Profile...</span>
              </>
            ) : (
              <span>Complete Setup</span>
            )}
          </button>
        </form>
      </div>
    </div>
  )
}

export default OnboardingProfile

