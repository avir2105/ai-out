import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useApp } from '../context/AppContext'
import { Sparkles, User, UserCircle } from 'lucide-react'

const OnboardingGender = () => {
  const navigate = useNavigate()
  const { setUser } = useApp()
  const [selectedGender, setSelectedGender] = useState('')

  const handleContinue = () => {
    if (selectedGender) {
      setUser({ gender: selectedGender })
      navigate('/onboarding/profile')
    }
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-purple-50 via-pink-50 to-blue-50 flex items-center justify-center p-4">
      <div className="max-w-2xl w-full bg-white rounded-3xl shadow-2xl p-8 md:p-12 animate-fade-in">
        {/* Header */}
        <div className="text-center mb-8">
          <div className="w-16 h-16 gradient-primary rounded-2xl flex items-center justify-center mx-auto mb-4">
            <Sparkles className="w-10 h-10 text-white" />
          </div>
          <h1 className="text-4xl font-bold mb-3">
            <span className="bg-gradient-to-r from-purple-600 to-pink-600 bg-clip-text text-transparent">
              Welcome to StyleAI
            </span>
          </h1>
          <p className="text-lg text-gray-600">Let's personalize your experience</p>
        </div>

        {/* Progress Indicator */}
        <div className="flex items-center justify-center mb-8">
          <div className="flex items-center space-x-2">
            <div className="w-3 h-3 rounded-full bg-gradient-to-r from-purple-600 to-pink-600"></div>
            <div className="w-20 h-1 bg-gray-200"></div>
            <div className="w-3 h-3 rounded-full bg-gray-200"></div>
          </div>
          <span className="ml-4 text-sm text-gray-500">Step 1 of 2</span>
        </div>

        {/* Gender Selection */}
        <div className="mb-8">
          <h2 className="text-2xl font-bold text-gray-800 mb-6 text-center">Select Your Gender</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {/* Male Option */}
            <button
              onClick={() => setSelectedGender('Male')}
              className={`group relative overflow-hidden rounded-2xl p-8 border-2 transition-all transform hover:scale-105 ${
                selectedGender === 'Male'
                  ? 'border-purple-600 bg-gradient-to-br from-purple-50 to-pink-50 shadow-lg'
                  : 'border-gray-200 hover:border-purple-300 bg-white'
              }`}
            >
              <div className="flex flex-col items-center">
                <div
                  className={`w-20 h-20 rounded-2xl flex items-center justify-center mb-4 transition-all ${
                    selectedGender === 'Male'
                      ? 'gradient-primary'
                      : 'bg-gray-100 group-hover:bg-purple-100'
                  }`}
                >
                  <User
                    className={`w-10 h-10 ${
                      selectedGender === 'Male' ? 'text-white' : 'text-gray-600 group-hover:text-purple-600'
                    }`}
                  />
                </div>
                <h3 className="text-2xl font-bold text-gray-800 mb-2">Male</h3>
                <p className="text-gray-600 text-center">Tailored fashion for men</p>
              </div>
              {selectedGender === 'Male' && (
                <div className="absolute top-4 right-4">
                  <div className="w-8 h-8 rounded-full bg-gradient-to-r from-purple-600 to-pink-600 flex items-center justify-center">
                    <svg className="w-5 h-5 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={3} d="M5 13l4 4L19 7" />
                    </svg>
                  </div>
                </div>
              )}
            </button>

            {/* Female Option */}
            <button
              onClick={() => setSelectedGender('Female')}
              className={`group relative overflow-hidden rounded-2xl p-8 border-2 transition-all transform hover:scale-105 ${
                selectedGender === 'Female'
                  ? 'border-purple-600 bg-gradient-to-br from-purple-50 to-pink-50 shadow-lg'
                  : 'border-gray-200 hover:border-purple-300 bg-white'
              }`}
            >
              <div className="flex flex-col items-center">
                <div
                  className={`w-20 h-20 rounded-2xl flex items-center justify-center mb-4 transition-all ${
                    selectedGender === 'Female'
                      ? 'gradient-secondary'
                      : 'bg-gray-100 group-hover:bg-pink-100'
                  }`}
                >
                  <UserCircle
                    className={`w-10 h-10 ${
                      selectedGender === 'Female' ? 'text-white' : 'text-gray-600 group-hover:text-pink-600'
                    }`}
                  />
                </div>
                <h3 className="text-2xl font-bold text-gray-800 mb-2">Female</h3>
                <p className="text-gray-600 text-center">Tailored fashion for women</p>
              </div>
              {selectedGender === 'Female' && (
                <div className="absolute top-4 right-4">
                  <div className="w-8 h-8 rounded-full bg-gradient-to-r from-purple-600 to-pink-600 flex items-center justify-center">
                    <svg className="w-5 h-5 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={3} d="M5 13l4 4L19 7" />
                    </svg>
                  </div>
                </div>
              )}
            </button>
          </div>
        </div>

        {/* Continue Button */}
        <button
          onClick={handleContinue}
          disabled={!selectedGender}
          className={`w-full py-4 rounded-xl text-lg font-bold transition-all ${
            selectedGender
              ? 'gradient-primary text-white shadow-lg hover:shadow-xl transform hover:scale-105'
              : 'bg-gray-200 text-gray-400 cursor-not-allowed'
          }`}
        >
          Continue
        </button>
      </div>
    </div>
  )
}

export default OnboardingGender

