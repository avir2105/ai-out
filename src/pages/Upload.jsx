import { useState } from 'react'
import { useApp } from '../context/AppContext'
import { useNavigate } from 'react-router-dom'
import { Upload as UploadIcon, X, Check, Image as ImageIcon, Sparkles, AlertCircle } from 'lucide-react'
import { apiService } from '../services/api'

const Upload = () => {
  const { user, addToWardrobe, setWardrobe } = useApp()
  const navigate = useNavigate()
  const [selectedFiles, setSelectedFiles] = useState([])
  const [isProcessing, setIsProcessing] = useState(false)
  const [processedItems, setProcessedItems] = useState([])
  const [errors, setErrors] = useState([])
  const [processingMode, setProcessingMode] = useState('ai') // 'ai' or 'manual'

  // Mock categories and attributes for demo
  const categories = ['Jeans', 'Dress', 'T-Shirt', 'Shirt', 'Jacket', 'Skirt', 'Shoes', 'Accessories']
  const colors = ['Black', 'White', 'Blue', 'Red', 'Green', 'Yellow', 'Pink', 'Gray', 'Brown', 'Purple']
  const styles = ['Casual', 'Formal', 'Sporty', 'Elegant', 'Vintage', 'Modern', 'Bohemian', 'Streetwear']
  const occasions = ['Casual', 'Party', 'Formal', 'Work', 'Sport', 'Beach', 'Date Night']

  const handleFileSelect = (e) => {
    const files = Array.from(e.target.files)
    const fileData = files.map((file, index) => ({
      id: Date.now() + index,
      file,
      preview: URL.createObjectURL(file),
      category: categories[Math.floor(Math.random() * categories.length)],
      color: colors[Math.floor(Math.random() * colors.length)],
      style: styles[Math.floor(Math.random() * styles.length)],
      occasion: [occasions[Math.floor(Math.random() * occasions.length)]],
      status: 'pending'
    }))
    setSelectedFiles([...selectedFiles, ...fileData])
  }

  const removeFile = (id) => {
    setSelectedFiles(selectedFiles.filter(file => file.id !== id))
  }

  const updateItem = (id, field, value) => {
    setSelectedFiles(selectedFiles.map(file => 
      file.id === id ? { ...file, [field]: value } : file
    ))
  }

  const toggleOccasion = (id, occasion) => {
    setSelectedFiles(selectedFiles.map(file => {
      if (file.id === id) {
        const currentOccasions = file.occasion || []
        return {
          ...file,
          occasion: currentOccasions.includes(occasion)
            ? currentOccasions.filter(o => o !== occasion)
            : [...currentOccasions, occasion]
        }
      }
      return file
    }))
  }

  const handleProcess = async () => {
    if (!user || !user.userId) {
      setErrors(['Please complete your profile first'])
      return
    }

    setIsProcessing(true)
    setErrors([])
    const uploadErrors = []
    
    try {
      // Process each file
      for (let i = 0; i < selectedFiles.length; i++) {
        const item = selectedFiles[i]
        
        try {
          let result
          
          if (processingMode === 'ai') {
            // Upload to backend with AI classification
            result = await apiService.uploadImage(user.userId, item.file)
          } else {
            // Upload to backend with manual metadata
            const metadata = {
              category: item.category,
              color: item.color,
              style: item.style,
              occasion: item.occasion || []
            }
            result = await apiService.uploadImageManual(user.userId, item.file, metadata)
          }
          
          // Add to local state
          addToWardrobe(result)
          
          setProcessedItems(prev => [...prev, result])
          setSelectedFiles(prev => prev.map(file => 
            file.id === item.id ? { ...file, status: 'processed' } : file
          ))
        } catch (error) {
          console.error(`Error processing ${item.file.name}:`, error)
          uploadErrors.push(`${item.file.name}: ${error.message}`)
          setSelectedFiles(prev => prev.map(file => 
            file.id === item.id ? { ...file, status: 'error', error: error.message } : file
          ))
        }
      }
      
      setErrors(uploadErrors)
      setIsProcessing(false)
      
      // If all successful, redirect to wardrobe
      if (uploadErrors.length === 0) {
        setTimeout(() => {
          navigate('/wardrobe')
        }, 1500)
      }
    } catch (error) {
      console.error('Upload error:', error)
      setErrors([error.message])
      setIsProcessing(false)
    }
  }

  return (
    <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      {/* Header */}
      <div className="mb-8">
        <h1 className="text-4xl font-bold text-gray-800 mb-2">
          <span className="bg-gradient-to-r from-purple-600 to-pink-600 bg-clip-text text-transparent">
            Upload Outfits
          </span>
        </h1>
        <p className="text-lg text-gray-600">Add new items to your digital wardrobe</p>
      </div>

      {/* Processing Mode Selection */}
      {selectedFiles.length > 0 && (
        <div className="mb-6 bg-white rounded-2xl shadow-lg p-6">
          <h3 className="text-lg font-bold text-gray-800 mb-4">Choose Processing Method</h3>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {/* AI Processing Option */}
            <div 
              className={`border-2 rounded-xl p-4 cursor-pointer transition-all ${
                processingMode === 'ai' 
                  ? 'border-purple-500 bg-purple-50' 
                  : 'border-gray-200 hover:border-purple-300'
              }`}
              onClick={() => setProcessingMode('ai')}
            >
              <div className="flex items-center space-x-3 mb-2">
                <div className={`w-6 h-6 rounded-full border-2 flex items-center justify-center ${
                  processingMode === 'ai' ? 'border-purple-500 bg-purple-500' : 'border-gray-300'
                }`}>
                  {processingMode === 'ai' && <div className="w-2 h-2 bg-white rounded-full"></div>}
                </div>
                <Sparkles className="w-5 h-5 text-purple-600" />
                <h4 className="font-bold text-gray-800">AI Processing</h4>
              </div>
              <p className="text-sm text-gray-600">
                Let our AI automatically classify your items using advanced vision models. 
                Perfect for quick uploads with accurate categorization.
              </p>
            </div>

            {/* Manual Processing Option */}
            <div 
              className={`border-2 rounded-xl p-4 cursor-pointer transition-all ${
                processingMode === 'manual' 
                  ? 'border-purple-500 bg-purple-50' 
                  : 'border-gray-200 hover:border-purple-300'
              }`}
              onClick={() => setProcessingMode('manual')}
            >
              <div className="flex items-center space-x-3 mb-2">
                <div className={`w-6 h-6 rounded-full border-2 flex items-center justify-center ${
                  processingMode === 'manual' ? 'border-purple-500 bg-purple-500' : 'border-gray-300'
                }`}>
                  {processingMode === 'manual' && <div className="w-2 h-2 bg-white rounded-full"></div>}
                </div>
                <ImageIcon className="w-5 h-5 text-purple-600" />
                <h4 className="font-bold text-gray-800">Manual Entry</h4>
              </div>
              <p className="text-sm text-gray-600">
                Enter details manually for precise control. Your entered information will be saved exactly as provided.
              </p>
            </div>
          </div>
        </div>
      )}

      {/* Upload Area */}
      {selectedFiles.length === 0 ? (
        <div className="bg-white rounded-2xl shadow-lg p-12">
          <label className="cursor-pointer block">
            <input
              type="file"
              multiple
              accept="image/*"
              onChange={handleFileSelect}
              className="hidden"
            />
            <div className="border-4 border-dashed border-gray-300 rounded-2xl p-12 hover:border-purple-500 transition-colors">
              <div className="text-center">
                <div className="w-24 h-24 gradient-primary rounded-2xl flex items-center justify-center mx-auto mb-6">
                  <UploadIcon className="w-12 h-12 text-white" />
                </div>
                <h3 className="text-2xl font-bold text-gray-800 mb-3">Upload Your Outfits</h3>
                <p className="text-gray-600 mb-6">
                  Drag and drop your photos here, or click to browse
                </p>
                <div className="inline-block px-8 py-3 gradient-primary text-white font-bold rounded-xl">
                  Choose Files
                </div>
                <p className="text-sm text-gray-500 mt-4">
                  Supports: JPG, PNG, WEBP (Max 10MB per file)
                </p>
              </div>
            </div>
          </label>
        </div>
      ) : (
        <>
          {/* Selected Files */}
          <div className="bg-white rounded-2xl shadow-lg p-6 mb-6">
            <div className="flex items-center justify-between mb-6">
              <h2 className="text-2xl font-bold text-gray-800">
                Selected Items ({selectedFiles.length})
              </h2>
              <label className="cursor-pointer">
                <input
                  type="file"
                  multiple
                  accept="image/*"
                  onChange={handleFileSelect}
                  className="hidden"
                />
                <div className="flex items-center space-x-2 px-4 py-2 border-2 border-purple-600 text-purple-600 font-semibold rounded-lg hover:bg-purple-50 transition-colors">
                  <UploadIcon className="w-5 h-5" />
                  <span>Add More</span>
                </div>
              </label>
            </div>

            <div className="space-y-6">
              {selectedFiles.map((item, index) => (
                <div
                  key={item.id}
                  className="border-2 border-gray-200 rounded-2xl p-6 hover:border-purple-300 transition-colors animate-fade-in"
                >
                  <div className="flex flex-col md:flex-row gap-6">
                    {/* Image Preview */}
                    <div className="flex-shrink-0">
                      <div className="w-48 h-48 rounded-xl overflow-hidden bg-gray-100 relative">
                        <img
                          src={item.preview}
                          alt="Preview"
                          className="w-full h-full object-cover"
                        />
                        {item.status === 'processed' && (
                          <div className="absolute inset-0 bg-green-500/90 flex items-center justify-center">
                            <Check className="w-12 h-12 text-white" />
                          </div>
                        )}
                        {item.status === 'pending' && !isProcessing && (
                          <button
                            onClick={() => removeFile(item.id)}
                            className="absolute top-2 right-2 p-2 bg-red-500 text-white rounded-lg hover:bg-red-600 transition-colors"
                          >
                            <X className="w-4 h-4" />
                          </button>
                        )}
                      </div>
                    </div>

                    {/* Item Details */}
                    <div className="flex-1 space-y-4">
                      {processingMode === 'manual' && (
                        <>
                          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                            <div>
                              <label className="block text-sm font-semibold text-gray-700 mb-2">Category</label>
                              <select
                                value={item.category}
                                onChange={(e) => updateItem(item.id, 'category', e.target.value)}
                                disabled={isProcessing}
                                className="w-full px-3 py-2 rounded-lg border-2 border-gray-200 focus:border-purple-600 focus:outline-none"
                              >
                                {categories.map(cat => (
                                  <option key={cat} value={cat}>{cat}</option>
                                ))}
                              </select>
                            </div>

                            <div>
                              <label className="block text-sm font-semibold text-gray-700 mb-2">Color</label>
                              <select
                                value={item.color}
                                onChange={(e) => updateItem(item.id, 'color', e.target.value)}
                                disabled={isProcessing}
                                className="w-full px-3 py-2 rounded-lg border-2 border-gray-200 focus:border-purple-600 focus:outline-none"
                              >
                                {colors.map(color => (
                                  <option key={color} value={color}>{color}</option>
                                ))}
                              </select>
                            </div>

                            <div>
                              <label className="block text-sm font-semibold text-gray-700 mb-2">Style</label>
                              <select
                                value={item.style}
                                onChange={(e) => updateItem(item.id, 'style', e.target.value)}
                                disabled={isProcessing}
                                className="w-full px-3 py-2 rounded-lg border-2 border-gray-200 focus:border-purple-600 focus:outline-none"
                              >
                                {styles.map(style => (
                                  <option key={style} value={style}>{style}</option>
                                ))}
                              </select>
                            </div>
                          </div>

                          <div>
                            <label className="block text-sm font-semibold text-gray-700 mb-2">Occasions</label>
                            <div className="flex flex-wrap gap-2">
                              {occasions.map(occasion => (
                                <button
                                  key={occasion}
                                  type="button"
                                  onClick={() => toggleOccasion(item.id, occasion)}
                                  disabled={isProcessing}
                                  className={`px-4 py-2 rounded-full text-sm font-medium transition-all ${
                                    item.occasion?.includes(occasion)
                                      ? 'bg-gradient-to-r from-purple-600 to-pink-600 text-white'
                                      : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                                  }`}
                                >
                                  {occasion}
                                </button>
                              ))}
                            </div>
                          </div>
                        </>
                      )}

                      {processingMode === 'ai' && (
                        <div className="bg-gradient-to-r from-purple-50 to-pink-50 border-2 border-purple-200 rounded-xl p-4">
                          <div className="flex items-center space-x-3">
                            <Sparkles className="w-5 h-5 text-purple-600" />
                            <div>
                              <h4 className="font-semibold text-gray-800">AI Classification</h4>
                              <p className="text-sm text-gray-600">
                                Our AI will automatically analyze this image and classify the item's category, color, style, and occasions.
                              </p>
                            </div>
                          </div>
                        </div>
                      )}

                      {item.status === 'processed' && (
                        <div className="flex items-center space-x-2 text-green-600">
                          <Check className="w-5 h-5" />
                          <span className="font-semibold">Added to wardrobe!</span>
                        </div>
                      )}
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Action Buttons */}
          <div className="flex justify-end space-x-4">
            <button
              onClick={() => setSelectedFiles([])}
              disabled={isProcessing}
              className="px-6 py-3 border-2 border-gray-300 text-gray-700 font-semibold rounded-xl hover:bg-gray-50 transition-colors disabled:opacity-50"
            >
              Clear All
            </button>
            <button
              onClick={handleProcess}
              disabled={isProcessing || selectedFiles.length === 0}
              className="flex items-center space-x-2 px-8 py-3 gradient-primary text-white font-bold rounded-xl hover:shadow-lg transform hover:scale-105 transition-all disabled:opacity-50 disabled:transform-none"
            >
              {isProcessing ? (
                <>
                  <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-white"></div>
                  <span>Processing... ({processedItems.length}/{selectedFiles.length})</span>
                </>
              ) : (
                <>
                  {processingMode === 'ai' ? (
                    <>
                      <Sparkles className="w-5 h-5" />
                      <span>Process with AI</span>
                    </>
                  ) : (
                    <>
                      <Check className="w-5 h-5" />
                      <span>Save Manual Entry</span>
                    </>
                  )}
                </>
              )}
            </button>
          </div>

          {/* Processing Info */}
          {isProcessing && (
            <div className="mt-6 bg-gradient-to-r from-purple-50 to-pink-50 border-2 border-purple-200 rounded-2xl p-6 animate-fade-in">
              <div className="flex items-start space-x-4">
                <div className="w-12 h-12 gradient-primary rounded-xl flex items-center justify-center flex-shrink-0">
                  {processingMode === 'ai' ? (
                    <Sparkles className="w-6 h-6 text-white animate-pulse" />
                  ) : (
                    <Check className="w-6 h-6 text-white" />
                  )}
                </div>
                <div className="flex-1">
                  <h3 className="text-lg font-bold text-gray-800 mb-2">
                    {processingMode === 'ai' ? 'AI Processing in Progress' : 'Saving Manual Entries'}
                  </h3>
                  <p className="text-gray-600 mb-3">
                    {processingMode === 'ai' 
                      ? 'Our AI is analyzing your items using advanced vision models to classify category, color, style, and suggest occasions.'
                      : 'Saving your manually entered details to your wardrobe.'
                    }
                  </p>
                  <div className="w-full bg-gray-200 rounded-full h-2">
                    <div
                      className="gradient-primary h-2 rounded-full transition-all duration-500"
                      style={{ width: `${(processedItems.length / selectedFiles.length) * 100}%` }}
                    ></div>
                  </div>
                </div>
              </div>
            </div>
          )}

          {/* Error Messages */}
          {errors.length > 0 && (
            <div className="mt-6 bg-red-50 border-2 border-red-200 rounded-2xl p-6 animate-fade-in">
              <div className="flex items-start space-x-4">
                <AlertCircle className="w-6 h-6 text-red-600 flex-shrink-0 mt-1" />
                <div className="flex-1">
                  <h3 className="text-lg font-bold text-red-800 mb-2">Upload Errors</h3>
                  <ul className="list-disc list-inside space-y-1 text-red-700">
                    {errors.map((error, index) => (
                      <li key={index}>{error}</li>
                    ))}
                  </ul>
                </div>
              </div>
            </div>
          )}
        </>
      )}
    </div>
  )
}

export default Upload

