import { useApp } from '../context/AppContext'
import { useNavigate } from 'react-router-dom'
import { ShoppingBag, Upload, MessageCircle, TrendingUp, Sparkles, Calendar } from 'lucide-react'

const Dashboard = () => {
  const { user, wardrobe } = useApp()
  const navigate = useNavigate()

  const stats = [
    {
      label: 'Total Items',
      value: wardrobe.length,
      icon: ShoppingBag,
      gradient: 'from-purple-500 to-pink-500',
      bgGradient: 'from-purple-50 to-pink-50'
    },
    {
      label: 'Categories',
      value: new Set(wardrobe.map(item => item.category)).size,
      icon: TrendingUp,
      gradient: 'from-blue-500 to-cyan-500',
      bgGradient: 'from-blue-50 to-cyan-50'
    },
    {
      label: 'Outfits Created',
      value: Math.floor(wardrobe.length / 3),
      icon: Sparkles,
      gradient: 'from-pink-500 to-rose-500',
      bgGradient: 'from-pink-50 to-rose-50'
    },
    {
      label: 'This Month',
      value: wardrobe.filter(item => {
        const itemDate = new Date(item.addedAt)
        const now = new Date()
        return itemDate.getMonth() === now.getMonth() && itemDate.getFullYear() === now.getFullYear()
      }).length,
      icon: Calendar,
      gradient: 'from-green-500 to-emerald-500',
      bgGradient: 'from-green-50 to-emerald-50'
    }
  ]

  const quickActions = [
    {
      title: 'Upload Outfits',
      description: 'Add new items to your wardrobe',
      icon: Upload,
      gradient: 'from-purple-600 to-pink-600',
      action: () => navigate('/upload')
    },
    {
      title: 'AI Stylist',
      description: 'Get personalized recommendations',
      icon: MessageCircle,
      gradient: 'from-blue-600 to-cyan-600',
      action: () => navigate('/stylist')
    },
    {
      title: 'Browse Wardrobe',
      description: 'View and manage your items',
      icon: ShoppingBag,
      gradient: 'from-pink-600 to-rose-600',
      action: () => navigate('/wardrobe')
    }
  ]

  const recentItems = wardrobe.slice(-6).reverse()

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      {/* Welcome Section */}
      <div className="mb-8 animate-fade-in">
        <h1 className="text-4xl font-bold text-gray-800 mb-2">
          Welcome back, <span className="bg-gradient-to-r from-purple-600 to-pink-600 bg-clip-text text-transparent">{user?.name}!</span>
        </h1>
        <p className="text-lg text-gray-600">Here's what's happening with your wardrobe today</p>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        {stats.map((stat, index) => {
          const Icon = stat.icon
          return (
            <div
              key={index}
              className={`bg-gradient-to-br ${stat.bgGradient} rounded-2xl p-6 shadow-lg hover:shadow-xl transform hover:-translate-y-1 transition-all animate-fade-in`}
              style={{ animationDelay: `${index * 0.1}s` }}
            >
              <div className="flex items-center justify-between mb-4">
                <div className={`w-12 h-12 rounded-xl bg-gradient-to-r ${stat.gradient} flex items-center justify-center`}>
                  <Icon className="w-6 h-6 text-white" />
                </div>
                <span className={`text-3xl font-bold bg-gradient-to-r ${stat.gradient} bg-clip-text text-transparent`}>
                  {stat.value}
                </span>
              </div>
              <p className="text-gray-700 font-semibold">{stat.label}</p>
            </div>
          )
        })}
      </div>

      {/* Quick Actions */}
      <div className="mb-8">
        <h2 className="text-2xl font-bold text-gray-800 mb-6">Quick Actions</h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          {quickActions.map((action, index) => {
            const Icon = action.icon
            return (
              <button
                key={index}
                onClick={action.action}
                className="bg-white rounded-2xl p-6 shadow-lg hover:shadow-2xl transform hover:-translate-y-2 transition-all text-left group animate-fade-in"
                style={{ animationDelay: `${(index + 4) * 0.1}s` }}
              >
                <div className={`w-14 h-14 rounded-xl bg-gradient-to-r ${action.gradient} flex items-center justify-center mb-4 group-hover:scale-110 transition-transform`}>
                  <Icon className="w-8 h-8 text-white" />
                </div>
                <h3 className="text-xl font-bold text-gray-800 mb-2">{action.title}</h3>
                <p className="text-gray-600">{action.description}</p>
              </button>
            )
          })}
        </div>
      </div>

      {/* Recent Items */}
      {recentItems.length > 0 ? (
        <div className="mb-8">
          <div className="flex items-center justify-between mb-6">
            <h2 className="text-2xl font-bold text-gray-800">Recent Items</h2>
            <button
              onClick={() => navigate('/wardrobe')}
              className="text-purple-600 hover:text-purple-700 font-semibold flex items-center space-x-2 group"
            >
              <span>View All</span>
              <svg
                className="w-5 h-5 group-hover:translate-x-1 transition-transform"
                fill="none"
                viewBox="0 0 24 24"
                stroke="currentColor"
              >
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
              </svg>
            </button>
          </div>
          <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4">
            {recentItems.map((item, index) => (
              <div
                key={item.id}
                className="bg-white rounded-xl p-4 shadow-md hover:shadow-xl transform hover:-translate-y-1 transition-all animate-fade-in"
                style={{ animationDelay: `${(index + 7) * 0.1}s` }}
              >
                <div className="aspect-square bg-gradient-to-br from-gray-100 to-gray-200 rounded-lg mb-3 flex items-center justify-center">
                  <ShoppingBag className="w-8 h-8 text-gray-400" />
                </div>
                <p className="font-semibold text-gray-800 text-sm mb-1 truncate">{item.category}</p>
                <p className="text-xs text-gray-500">{item.color}</p>
              </div>
            ))}
          </div>
        </div>
      ) : (
        <div className="bg-white rounded-2xl p-12 shadow-lg text-center">
          <div className="w-20 h-20 gradient-primary rounded-2xl flex items-center justify-center mx-auto mb-6">
            <Upload className="w-10 h-10 text-white" />
          </div>
          <h3 className="text-2xl font-bold text-gray-800 mb-3">Your wardrobe is empty</h3>
          <p className="text-gray-600 mb-6 max-w-md mx-auto">
            Start building your digital wardrobe by uploading photos of your outfits
          </p>
          <button
            onClick={() => navigate('/upload')}
            className="px-8 py-3 gradient-primary text-white font-bold rounded-xl hover:shadow-lg transform hover:scale-105 transition-all"
          >
            Upload Your First Item
          </button>
        </div>
      )}

      {/* AI Stylist Promo */}
      <div className="gradient-primary rounded-2xl p-8 md:p-12 text-white shadow-2xl">
        <div className="flex flex-col md:flex-row items-center justify-between">
          <div className="mb-6 md:mb-0 md:mr-8">
            <h2 className="text-3xl font-bold mb-3">Need styling help?</h2>
            <p className="text-lg text-white/90 mb-4">
              Chat with your AI stylist to get personalized outfit recommendations for any occasion
            </p>
            <button
              onClick={() => navigate('/stylist')}
              className="px-6 py-3 bg-white text-purple-600 font-bold rounded-xl hover:shadow-lg transform hover:scale-105 transition-all"
            >
              Chat with AI Stylist
            </button>
          </div>
          <div className="flex-shrink-0">
            <div className="w-32 h-32 bg-white/20 backdrop-blur-sm rounded-2xl flex items-center justify-center">
              <MessageCircle className="w-16 h-16 text-white" />
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

export default Dashboard

