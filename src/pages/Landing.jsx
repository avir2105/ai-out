import { Link, useNavigate } from 'react-router-dom'
import { Sparkles, ShoppingBag, MessageCircle, Wand2, Smartphone, TrendingUp } from 'lucide-react'

const Landing = () => {
  const navigate = useNavigate()
  const features = [
    {
      icon: ShoppingBag,
      title: 'Digital Wardrobe',
      description: 'Upload and organize all your outfits in one place with AI-powered classification'
    },
    {
      icon: Wand2,
      title: 'Smart Recommendations',
      description: 'Get personalized outfit suggestions based on occasion, weather, and your style'
    },
    {
      icon: MessageCircle,
      title: 'AI Stylist Chat',
      description: 'Chat with your personal AI stylist for instant fashion advice and tips'
    },
    {
      icon: Smartphone,
      title: 'Mobile Friendly',
      description: 'Access your wardrobe anywhere, anytime from any device'
    },
    {
      icon: TrendingUp,
      title: 'Style Analytics',
      description: 'Track your most worn items and discover new styling possibilities'
    },
    {
      icon: Sparkles,
      title: 'AI-Powered',
      description: 'Powered by cutting-edge AI for accurate classification and recommendations'
    }
  ]

  return (
    <div className="min-h-screen bg-gradient-to-br from-purple-50 via-pink-50 to-blue-50">
      {/* Header */}
      <header className="bg-white/80 backdrop-blur-sm shadow-sm sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <div className="flex justify-between items-center">
            <div className="flex items-center space-x-2">
              <div className="w-10 h-10 gradient-primary rounded-xl flex items-center justify-center">
                <Sparkles className="w-6 h-6 text-white" />
              </div>
              <span className="text-2xl font-bold bg-gradient-to-r from-purple-600 to-pink-600 bg-clip-text text-transparent">
                StyleAI
              </span>
            </div>
            <div className="flex items-center space-x-3">
              <button
                onClick={() => navigate('/login')}
                className="px-6 py-2 text-purple-600 font-semibold rounded-full hover:bg-purple-50 transition-all cursor-pointer"
              >
                Sign In
              </button>
              <button
                onClick={() => navigate('/register')}
                className="px-6 py-2 gradient-primary text-white font-semibold rounded-full hover:shadow-lg transform hover:scale-105 transition-all cursor-pointer"
              >
                Sign Up
              </button>
            </div>
          </div>
        </div>
      </header>

      {/* Hero Section */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pt-20 pb-16 text-center">
        <div className="animate-fade-in">
          <h1 className="text-5xl md:text-7xl font-extrabold mb-6">
            <span className="bg-gradient-to-r from-purple-600 via-pink-600 to-blue-600 bg-clip-text text-transparent">
              Your Personal AI
            </span>
            <br />
            <span className="text-gray-800">Style Assistant</span>
          </h1>
          <p className="text-xl md:text-2xl text-gray-600 mb-8 max-w-3xl mx-auto">
            Digitize your wardrobe, get AI-powered outfit recommendations, and never wonder what to wear again
          </p>
          <div className="flex flex-col sm:flex-row gap-4 justify-center items-center">
            <button
              onClick={() => navigate('/register')}
              className="px-8 py-4 gradient-primary text-white text-lg font-bold rounded-full hover:shadow-2xl transform hover:scale-105 transition-all cursor-pointer"
            >
              Get Started Free
            </button>
            <button
              onClick={() => navigate('/login')}
              className="px-8 py-4 bg-white text-purple-600 text-lg font-bold rounded-full hover:shadow-lg border-2 border-purple-200 transform hover:scale-105 transition-all cursor-pointer"
            >
              Sign In
            </button>
          </div>
        </div>

        {/* Hero Image Placeholder */}
        <div className="mt-16 relative">
          <div className="w-full h-96 bg-gradient-to-br from-purple-200 to-pink-200 rounded-3xl shadow-2xl flex items-center justify-center">
            <div className="text-center">
              <Sparkles className="w-24 h-24 text-purple-600 mx-auto mb-4" />
              <p className="text-2xl font-semibold text-purple-800">Your AI Stylist Dashboard</p>
            </div>
          </div>
        </div>
      </section>

      {/* Features Section */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-20">
        <h2 className="text-4xl md:text-5xl font-bold text-center mb-4">
          <span className="bg-gradient-to-r from-purple-600 to-pink-600 bg-clip-text text-transparent">
            Everything You Need
          </span>
        </h2>
        <p className="text-xl text-gray-600 text-center mb-12 max-w-2xl mx-auto">
          Transform the way you dress with AI-powered fashion technology
        </p>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
          {features.map((feature, index) => {
            const Icon = feature.icon
            return (
              <div
                key={index}
                className="bg-white rounded-2xl p-8 shadow-lg hover:shadow-2xl transform hover:-translate-y-2 transition-all animate-fade-in"
                style={{ animationDelay: `${index * 0.1}s` }}
              >
                <div className="w-14 h-14 gradient-primary rounded-xl flex items-center justify-center mb-4">
                  <Icon className="w-8 h-8 text-white" />
                </div>
                <h3 className="text-xl font-bold text-gray-800 mb-3">{feature.title}</h3>
                <p className="text-gray-600">{feature.description}</p>
              </div>
            )
          })}
        </div>
      </section>

      {/* CTA Section */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-20">
        <div className="gradient-primary rounded-3xl p-12 text-center shadow-2xl">
          <h2 className="text-4xl md:text-5xl font-bold text-white mb-6">
            Ready to Transform Your Style?
          </h2>
          <p className="text-xl text-white/90 mb-8 max-w-2xl mx-auto">
            Join thousands of fashion-forward individuals who trust AI to elevate their style
          </p>
          <button
            onClick={() => navigate('/register')}
            className="inline-block px-10 py-4 bg-white text-purple-600 text-lg font-bold rounded-full hover:shadow-2xl transform hover:scale-105 transition-all cursor-pointer"
          >
            Get Started Free
          </button>
        </div>
      </section>

      {/* Footer */}
      <footer className="bg-white/80 backdrop-blur-sm border-t border-gray-200 mt-20">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          <div className="flex flex-col md:flex-row justify-between items-center">
            <div className="flex items-center space-x-2 mb-4 md:mb-0">
              <div className="w-8 h-8 gradient-primary rounded-lg flex items-center justify-center">
                <Sparkles className="w-5 h-5 text-white" />
              </div>
              <span className="text-lg font-bold bg-gradient-to-r from-purple-600 to-pink-600 bg-clip-text text-transparent">
                StyleAI
              </span>
            </div>
            <p className="text-gray-600">© 2025 StyleAI. Prepared by Avinashsingh Rajput</p>
          </div>
        </div>
      </footer>
    </div>
  )
}

export default Landing

