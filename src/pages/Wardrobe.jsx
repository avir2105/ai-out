import { useState, useEffect } from 'react'
import { useApp } from '../context/AppContext'
import { useNavigate } from 'react-router-dom'
import { ShoppingBag, Search, Filter, Plus, Trash2, Loader } from 'lucide-react'
import { apiService } from '../services/api'

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

const Wardrobe = () => {
  const { user, wardrobe, setWardrobe, removeFromWardrobe } = useApp()
  const navigate = useNavigate()
  const [searchTerm, setSearchTerm] = useState('')
  const [selectedCategory, setSelectedCategory] = useState('All')
  const [selectedColor, setSelectedColor] = useState('All')
  const [showFilters, setShowFilters] = useState(false)
  const [isLoading, setIsLoading] = useState(true)
  const [error, setError] = useState(null)

  // Fetch wardrobe items from backend
  useEffect(() => {
    const fetchWardrobe = async () => {
      if (!user || !user.userId) {
        setIsLoading(false)
        return
      }

      try {
        setIsLoading(true)
        setError(null)
        const items = await apiService.getWardrobeItems(user.userId)
        // Normalize backend response: item_id -> id
        const normalizedItems = items.map(item => ({
          ...item,
          id: item.item_id || item.id
        }))
        setWardrobe(normalizedItems)
      } catch (error) {
        console.error('Error fetching wardrobe:', error)
        setError(error.message)
      } finally {
        setIsLoading(false)
      }
    }

    fetchWardrobe()
  }, [user])

  // Get unique categories and colors
  const categories = ['All', ...new Set(wardrobe.map(item => item.category))]
  const colors = ['All', ...new Set(wardrobe.map(item => item.color))]

  // Filter items
  const filteredItems = wardrobe.filter(item => {
    const matchesSearch = item.category.toLowerCase().includes(searchTerm.toLowerCase()) ||
                         item.color.toLowerCase().includes(searchTerm.toLowerCase()) ||
                         item.style?.toLowerCase().includes(searchTerm.toLowerCase())
    const matchesCategory = selectedCategory === 'All' || item.category === selectedCategory
    const matchesColor = selectedColor === 'All' || item.color === selectedColor
    return matchesSearch && matchesCategory && matchesColor
  })

  const handleDelete = async (itemId) => {
    if (!window.confirm('Are you sure you want to remove this item from your wardrobe?')) {
      return
    }

    try {
      await apiService.deleteWardrobeItem(itemId)
      removeFromWardrobe(itemId)
    } catch (error) {
      console.error('Error deleting item:', error)
      alert(`Failed to delete item: ${error.message}`)
    }
  }

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      {/* Header */}
      <div className="flex flex-col md:flex-row md:items-center md:justify-between mb-8">
        <div>
          <h1 className="text-4xl font-bold text-gray-800 mb-2">
            <span className="bg-gradient-to-r from-purple-600 to-pink-600 bg-clip-text text-transparent">
              My Wardrobe
            </span>
          </h1>
          <p className="text-lg text-gray-600">{filteredItems.length} items in your collection</p>
        </div>
        <button
          onClick={() => navigate('/upload')}
          className="mt-4 md:mt-0 flex items-center space-x-2 px-6 py-3 gradient-primary text-white font-bold rounded-xl hover:shadow-lg transform hover:scale-105 transition-all"
        >
          <Plus className="w-5 h-5" />
          <span>Add Items</span>
        </button>
      </div>

      {/* Search and Filter Bar */}
      <div className="bg-white rounded-2xl shadow-lg p-4 mb-8">
        <div className="flex flex-col md:flex-row gap-4">
          {/* Search */}
          <div className="flex-1 relative">
            <Search className="absolute left-4 top-1/2 transform -translate-y-1/2 w-5 h-5 text-gray-400" />
            <input
              type="text"
              placeholder="Search by category, color, or style..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="w-full pl-12 pr-4 py-3 rounded-xl border-2 border-gray-200 focus:border-purple-600 focus:outline-none transition-colors"
            />
          </div>

          {/* Filter Button */}
          <button
            onClick={() => setShowFilters(!showFilters)}
            className="flex items-center justify-center space-x-2 px-6 py-3 rounded-xl border-2 border-gray-200 hover:border-purple-600 transition-colors"
          >
            <Filter className="w-5 h-5" />
            <span className="font-medium">Filters</span>
          </button>
        </div>

        {/* Filter Options */}
        {showFilters && (
          <div className="mt-4 pt-4 border-t border-gray-200 grid grid-cols-1 md:grid-cols-2 gap-4 animate-fade-in">
            <div>
              <label className="block text-sm font-semibold text-gray-700 mb-2">Category</label>
              <select
                value={selectedCategory}
                onChange={(e) => setSelectedCategory(e.target.value)}
                className="w-full px-4 py-2 rounded-lg border-2 border-gray-200 focus:border-purple-600 focus:outline-none"
              >
                {categories.map(category => (
                  <option key={category} value={category}>{category}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-sm font-semibold text-gray-700 mb-2">Color</label>
              <select
                value={selectedColor}
                onChange={(e) => setSelectedColor(e.target.value)}
                className="w-full px-4 py-2 rounded-lg border-2 border-gray-200 focus:border-purple-600 focus:outline-none"
              >
                {colors.map(color => (
                  <option key={color} value={color}>{color}</option>
                ))}
              </select>
            </div>
          </div>
        )}
      </div>

      {/* Loading State */}
      {isLoading ? (
        <div className="bg-white rounded-2xl p-12 shadow-lg text-center">
          <Loader className="w-12 h-12 text-purple-600 animate-spin mx-auto mb-4" />
          <p className="text-gray-600">Loading your wardrobe...</p>
        </div>
      ) : error ? (
        <div className="bg-red-50 rounded-2xl p-12 shadow-lg text-center border-2 border-red-200">
          <p className="text-red-600 font-semibold mb-2">Error loading wardrobe</p>
          <p className="text-red-500">{error}</p>
        </div>
      ) : filteredItems.length > 0 ? (
        <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 gap-6">
          {filteredItems.map((item, index) => (
            <div
              key={item.id}
              className="bg-white rounded-2xl shadow-lg hover:shadow-2xl transform hover:-translate-y-2 transition-all overflow-hidden group animate-fade-in"
              style={{ animationDelay: `${index * 0.05}s` }}
            >
              {/* Image */}
              <div className="aspect-square bg-gradient-to-br from-gray-100 to-gray-200 relative overflow-hidden">
                {item.image_url ? (
                  <img
                    src={`${API_BASE_URL}${item.image_url}`}
                    alt={`${item.category} - ${item.color}`}
                    className="w-full h-full object-cover"
                    onError={(e) => {
                      e.target.style.display = 'none';
                      e.target.nextElementSibling.style.display = 'flex';
                    }}
                  />
                ) : null}
                <div className="absolute inset-0 flex items-center justify-center" style={{ display: item.image_url ? 'none' : 'flex' }}>
                  <ShoppingBag className="w-16 h-16 text-gray-400" />
                </div>
                {/* Action Buttons */}
                <div className="absolute top-2 right-2 opacity-0 group-hover:opacity-100 transition-opacity flex gap-2">
                  <button
                    onClick={() => handleDelete(item.id)}
                    className="p-2 bg-red-500 text-white rounded-lg hover:bg-red-600 transition-colors"
                  >
                    <Trash2 className="w-4 h-4" />
                  </button>
                </div>
                {/* Item ID Badge */}
                <div className="absolute top-2 left-2">
                  <span className="px-3 py-1 bg-white/90 backdrop-blur-sm rounded-full text-xs font-bold text-purple-600">
                    {item.id}
                  </span>
                </div>
              </div>

              {/* Info */}
              <div className="p-4">
                <h3 className="font-bold text-gray-800 text-lg mb-1 truncate">{item.category}</h3>
                <p className="text-sm text-gray-600 mb-2">{item.color}</p>
                {item.style && (
                  <span className="inline-block px-3 py-1 bg-purple-100 text-purple-700 text-xs font-medium rounded-full">
                    {item.style}
                  </span>
                )}
                {item.occasion && item.occasion.length > 0 && (
                  <div className="mt-2 flex flex-wrap gap-1">
                    {item.occasion.slice(0, 2).map((occ, idx) => (
                      <span key={idx} className="text-xs text-gray-500">
                        {occ}{idx < item.occasion.slice(0, 2).length - 1 ? ',' : ''}
                      </span>
                    ))}
                  </div>
                )}
              </div>
            </div>
          ))}
        </div>
      ) : (
        <div className="bg-white rounded-2xl p-12 shadow-lg text-center">
          <div className="w-20 h-20 gradient-primary rounded-2xl flex items-center justify-center mx-auto mb-6">
            <ShoppingBag className="w-10 h-10 text-white" />
          </div>
          <h3 className="text-2xl font-bold text-gray-800 mb-3">No items found</h3>
          <p className="text-gray-600 mb-6 max-w-md mx-auto">
            {wardrobe.length === 0
              ? "Start building your digital wardrobe by uploading photos of your outfits"
              : "Try adjusting your search or filter criteria"}
          </p>
          {wardrobe.length === 0 && (
            <button
              onClick={() => navigate('/upload')}
              className="px-8 py-3 gradient-primary text-white font-bold rounded-xl hover:shadow-lg transform hover:scale-105 transition-all"
            >
              Upload Items
            </button>
          )}
        </div>
      )}
    </div>
  )
}

export default Wardrobe

