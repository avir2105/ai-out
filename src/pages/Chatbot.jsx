import { useState, useRef, useEffect } from 'react'
import { useApp } from '../context/AppContext'
import { Send, Sparkles, User, Bot, Image as ImageIcon, CheckCircle2 } from 'lucide-react'
import { apiService } from '../services/api'
import ReactMarkdown from 'react-markdown'

const Chatbot = () => {
  const { user, wardrobe, chatHistory, addChatMessage } = useApp()
  const [input, setInput] = useState('')
  const [isTyping, setIsTyping] = useState(false)
  const [sessionId, setSessionId] = useState(null)
  const [outfitState, setOutfitState] = useState({
    selectedItems: null,
    outfitStage: null
  })
  const messagesEndRef = useRef(null)

  useEffect(() => {
    scrollToBottom()
  }, [chatHistory, isTyping])

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  const handleSend = async () => {
    if (!input.trim() || !user || !user.userId) return

    const userMessage = {
      id: Date.now(),
      role: 'user',
      content: input,
      timestamp: new Date().toISOString()
    }

    addChatMessage(userMessage)
    const messageToSend = input
    setInput('')
    setIsTyping(true)

    try {
      // Prepare chat history for API
      const historyForApi = chatHistory.map(msg => ({
        role: msg.role === 'assistant' ? 'assistant' : 'user',
        content: msg.content
      }))

      // Call backend API
      const response = await apiService.sendMessage(user.userId, messageToSend, historyForApi, sessionId)
      
      // Store session_id for state persistence
      if (response.session_id && !sessionId) {
        setSessionId(response.session_id)
      }
      
      // Update outfit state from response (merge with existing state)
      if (response.selected_items || response.outfit_stage) {
        const mergedSelectedItems = {
          ...outfitState.selectedItems,
          ...(response.selected_items || {})
        }
        
        setOutfitState({
          selectedItems: mergedSelectedItems,
          outfitStage: response.outfit_stage || outfitState.outfitStage
        })
      }
      
      // Extract response content (backend returns message.content)
      const responseContent = response.message?.content || response.response || "Sorry, I couldn't generate a response."
      
      // Normalize outfit recommendations: item_id -> id
      const items = (response.outfit_recommendations || []).map(item => ({
        ...item,
        id: item.item_id || item.id
      }))
      
      // Determine if this is an outfit selection message (has items and outfit stage)
      const isOutfitSelection = items.length > 0 && (response.outfit_stage === 'searching_tops' || response.outfit_stage === 'searching_bottoms')
      
      const aiMessage = {
        id: Date.now() + 1,
        role: 'assistant',
        type: items.length > 0 ? 'outfit' : 'text',
        content: responseContent,
        items: items,
        outfitStage: response.outfit_stage,
        selectedItems: response.selected_items,
        isSelectable: isOutfitSelection, // Mark items as selectable when in selection mode
        timestamp: new Date().toISOString()
      }
      
      addChatMessage(aiMessage)
    } catch (error) {
      console.error('Error sending message:', error)
      const errorMessage = {
        id: Date.now() + 1,
        role: 'assistant',
        type: 'text',
        content: `Sorry, I encountered an error: ${error.message}. Please try again.`,
        timestamp: new Date().toISOString()
      }
      addChatMessage(errorMessage)
    } finally {
      setIsTyping(false)
    }
  }

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSend()
    }
  }

  const handleItemSelect = async (item, index, message) => {
    if (!user || !user.userId) return
    
    // Prevent double selection
    const isAlreadySelected = message.selectedItems && (
      (message.selectedItems.top && message.selectedItems.top.item_id === item.item_id) ||
      (message.selectedItems.bottom && message.selectedItems.bottom.item_id === item.item_id)
    )
    
    if (isAlreadySelected) {
      return // Item already selected, don't send again
    }
    
    // Get outfit stage from the message itself (more reliable than state)
    const currentStage = message.outfitStage || outfitState.outfitStage
    
    // Create selection message - be more specific to help LLM identify the item
    let selectionMessage = ''
    if (currentStage === 'searching_tops') {
      // Send both option number and item details for better identification
      selectionMessage = `I'll take option ${index + 1}`
      // Alternative: could also send item_id but LLM should understand option number
    } else if (currentStage === 'searching_bottoms') {
      selectionMessage = `I'll take option ${index + 1}`
    } else {
      // Fallback - identify by item characteristics
      selectionMessage = `I'll take the ${item.color} ${item.category}`
    }
    
    console.log('Selecting item:', { item, index, stage: currentStage, selectionMessage })
    
    // Send selection message
    const userMessage = {
      id: Date.now(),
      role: 'user',
      content: selectionMessage,
      timestamp: new Date().toISOString()
    }
    
    addChatMessage(userMessage)
    setIsTyping(true)
    
    try {
      const historyForApi = chatHistory.map(msg => ({
        role: msg.role === 'assistant' ? 'assistant' : 'user',
        content: msg.content
      }))
      
      const response = await apiService.sendMessage(user.userId, selectionMessage, historyForApi, sessionId)
      
      // Update session_id if provided
      if (response.session_id) {
        setSessionId(response.session_id)
      }
      
      // Update outfit state from backend response
      const newSelectedItems = response.selected_items || outfitState.selectedItems
      const newOutfitStage = response.outfit_stage || outfitState.outfitStage
      
      setOutfitState({
        selectedItems: newSelectedItems,
        outfitStage: newOutfitStage
      })
      
      console.log('Selection response:', { 
        selected_items: newSelectedItems, 
        outfit_stage: newOutfitStage,
        wardrobe_items_count: response.outfit_recommendations?.length || 0
      })
      
      const responseContent = response.message?.content || response.response || "Sorry, I couldn't generate a response."
      const items = (response.outfit_recommendations || []).map(item => ({
        ...item,
        id: item.item_id || item.id
      }))
      
      const isOutfitSelection = items.length > 0 && (response.outfit_stage === 'searching_tops' || response.outfit_stage === 'searching_bottoms')
      
      const aiMessage = {
        id: Date.now() + 1,
        role: 'assistant',
        type: items.length > 0 ? 'outfit' : 'text',
        content: responseContent,
        items: items,
        outfitStage: response.outfit_stage,
        selectedItems: response.selected_items,
        isSelectable: isOutfitSelection,
        timestamp: new Date().toISOString()
      }
      
      addChatMessage(aiMessage)
    } catch (error) {
      console.error('Error selecting item:', error)
      const errorMessage = {
        id: Date.now() + 1,
        role: 'assistant',
        type: 'text',
        content: `Sorry, I encountered an error: ${error.message}. Please try again.`,
        timestamp: new Date().toISOString()
      }
      addChatMessage(errorMessage)
    } finally {
      setIsTyping(false)
    }
  }

  const suggestedPrompts = [
    "What should I wear to work?",
    "Show me casual outfits",
    "I have a party tonight",
    "What goes with my blue shirt?",
    "Need something for a date",
    "Help me dress for an interview"
  ]

  return (
    <div className="h-[calc(100vh-80px)] max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-6 flex flex-col">
      {/* Header */}
      <div className="mb-4 flex-shrink-0">
        <h1 className="text-3xl md:text-4xl font-bold text-gray-800 mb-1">
          <span className="bg-gradient-to-r from-purple-600 to-pink-600 bg-clip-text text-transparent">
            AI Stylist
          </span>
        </h1>
        <p className="text-base md:text-lg text-gray-600">Your personal fashion assistant</p>
      </div>

      {/* Chat Container */}
      <div className="flex-1 bg-white rounded-2xl shadow-lg flex flex-col overflow-hidden min-h-0">
        {/* Messages */}
        <div className="flex-1 overflow-y-auto p-6 space-y-4">
          {chatHistory.length === 0 ? (
            <div className="h-full flex flex-col items-center justify-center">
              <div className="w-20 h-20 gradient-primary rounded-2xl flex items-center justify-center mb-6">
                <Sparkles className="w-12 h-12 text-white" />
              </div>
              <h2 className="text-2xl font-bold text-gray-800 mb-3">Ready to get dressed?</h2>
              <p className="text-gray-600 mb-6 text-center max-w-md">
                Ask about outfits, occasions, or what goes with your clothes.
              </p>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 max-w-2xl">
                {suggestedPrompts.map((prompt, index) => (
                  <button
                    key={index}
                    onClick={() => setInput(prompt)}
                    className="px-4 py-3 bg-gradient-to-r from-purple-50 to-pink-50 hover:from-purple-100 hover:to-pink-100 border border-purple-200 rounded-xl text-left transition-all transform hover:scale-105"
                  >
                    <p className="text-sm font-medium text-gray-700">{prompt}</p>
                  </button>
                ))}
              </div>
            </div>
          ) : (
            <>
              {chatHistory.map((message) => (
                <div
                  key={message.id}
                  className={`flex ${message.role === 'user' ? 'justify-end' : 'justify-start'} animate-fade-in`}
                >
                  <div className={`flex max-w-[80%] ${message.role === 'user' ? 'flex-row-reverse' : 'flex-row'} items-start gap-3`}>
                    {/* Avatar */}
                    <div className={`flex-shrink-0 w-10 h-10 rounded-full flex items-center justify-center ${
                      message.role === 'user' 
                        ? 'gradient-secondary' 
                        : 'gradient-primary'
                    }`}>
                      {message.role === 'user' ? (
                        <User className="w-6 h-6 text-white" />
                      ) : (
                        <Bot className="w-6 h-6 text-white" />
                      )}
                    </div>

                    {/* Message Content */}
                    <div className="flex-1">
                      <div className={`rounded-2xl p-4 ${
                        message.role === 'user'
                          ? 'bg-gradient-to-r from-purple-600 to-pink-600 text-white'
                          : 'bg-gray-100 text-gray-800'
                      }`}>
                        {message.role === 'user' ? (
                          <p className="whitespace-pre-wrap">{message.content}</p>
                        ) : (
                          <div className="prose prose-sm max-w-none">
                            <ReactMarkdown>{message.content}</ReactMarkdown>
                          </div>
                        )}
                      </div>

                      {/* Outfit Items */}
                      {message.type === 'outfit' && message.items && (
                        <div className="mt-3">
                          {/* Outfit Selection Progress Indicator */}
                          {(message.outfitStage === 'searching_tops' || message.outfitStage === 'searching_bottoms') && (
                            <div className="mb-3 p-3 bg-purple-50 border border-purple-200 rounded-lg">
                              <p className="text-sm font-medium text-purple-800">
                                {message.outfitStage === 'searching_tops' && '👔 Select a top wear option'}
                                {message.outfitStage === 'searching_bottoms' && '👖 Select a bottom wear option'}
                              </p>
                              <p className="text-xs text-purple-600 mt-1">
                                Click on an option below to select it
                              </p>
                            </div>
                          )}
                          
                          {/* Selected Items Display */}
                          {message.selectedItems && (message.selectedItems.top || message.selectedItems.bottom) && (
                            <div className="mb-3 p-3 bg-green-50 border border-green-200 rounded-lg">
                              <p className="text-sm font-medium text-green-800 mb-2">✓ Selected Items:</p>
                              <div className="flex flex-wrap gap-2">
                                {message.selectedItems.top && (
                                  <span className="px-2 py-1 bg-green-100 text-green-700 rounded text-xs font-medium">
                                    Top: {message.selectedItems.top.category}
                                  </span>
                                )}
                                {message.selectedItems.bottom && (
                                  <span className="px-2 py-1 bg-green-100 text-green-700 rounded text-xs font-medium">
                                    Bottom: {message.selectedItems.bottom.category}
                                  </span>
                                )}
                              </div>
                            </div>
                          )}
                          
                          <div className={`grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 gap-3 ${message.isSelectable ? 'cursor-pointer' : ''}`}>
                            {message.items.map((item, index) => {
                              const imageUrl = item.image_url ? 
                                `${import.meta.env.VITE_API_URL || 'http://localhost:8000'}${item.image_url}` : 
                                null;
                              
                              // Check if this item is selected by comparing item_id
                              const itemId = item.item_id || item.id
                              const isSelected = message.selectedItems && (
                                (message.selectedItems.top && (message.selectedItems.top.item_id === itemId || message.selectedItems.top.item_id === item.item_id)) ||
                                (message.selectedItems.bottom && (message.selectedItems.bottom.item_id === itemId || message.selectedItems.bottom.item_id === item.item_id))
                              )
                              
                              // Also check global outfit state for selected items
                              const isGloballySelected = outfitState.selectedItems && (
                                (outfitState.selectedItems.top && (outfitState.selectedItems.top.item_id === itemId || outfitState.selectedItems.top.item_id === item.item_id)) ||
                                (outfitState.selectedItems.bottom && (outfitState.selectedItems.bottom.item_id === itemId || outfitState.selectedItems.bottom.item_id === item.item_id))
                              )
                              
                              const itemIsSelected = isSelected || isGloballySelected
                              
                              return (
                                <div
                                  key={item.id || item.item_id}
                                  onClick={() => message.isSelectable && !itemIsSelected && handleItemSelect(item, index, message)}
                                  className={`bg-white rounded-lg shadow-sm p-3 border transition-all relative ${
                                    message.isSelectable 
                                      ? 'border-purple-300 hover:border-purple-500 hover:shadow-md cursor-pointer transform hover:scale-105' 
                                      : 'border-gray-200 hover:shadow-md'
                                  } ${itemIsSelected ? 'ring-2 ring-green-500 border-green-500 bg-green-50' : ''} ${
                                    message.isSelectable && !itemIsSelected ? 'hover:bg-purple-50' : ''
                                  }`}
                                >
                                  {message.isSelectable && (
                                    <div className="absolute top-2 right-2 bg-purple-600 text-white text-xs font-bold rounded-full w-6 h-6 flex items-center justify-center z-10 shadow-md">
                                      {index + 1}
                                    </div>
                                  )}
                                  {itemIsSelected && (
                                    <div className="absolute top-2 left-2 bg-green-500 text-white rounded-full p-1 z-10 shadow-md">
                                      <CheckCircle2 className="w-4 h-4" />
                                    </div>
                                  )}
                                  <div className="aspect-square rounded-md mb-2 overflow-hidden bg-gray-100">
                                    {imageUrl ? (
                                      <img 
                                        src={imageUrl} 
                                        alt={item.category}
                                        className="w-full h-full object-cover"
                                        onError={(e) => {
                                          e.target.style.display = 'none';
                                          e.target.nextSibling.style.display = 'flex';
                                        }}
                                      />
                                    ) : null}
                                    <div className={`w-full h-full flex items-center justify-center ${imageUrl ? 'hidden' : 'flex'}`}>
                                      <ImageIcon className="w-8 h-8 text-gray-400" />
                                    </div>
                                  </div>
                                  <p className="text-sm font-semibold text-gray-800 truncate">{item.category}</p>
                                  <p className="text-xs text-gray-600 mb-1">{item.color}</p>
                                  {item.style && (
                                    <p className="text-xs text-gray-500 truncate">{item.style}</p>
                                  )}
                                  {message.isSelectable && (
                                    <p className="text-xs text-purple-600 mt-1 font-medium">Click to select</p>
                                  )}
                                </div>
                              );
                            })}
                          </div>
                        </div>
                      )}

                      <p className="text-xs text-gray-500 mt-2">
                        {new Date(message.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                      </p>
                    </div>
                  </div>
                </div>
              ))}

              {isTyping && (
                <div className="flex justify-start animate-fade-in">
                  <div className="flex items-start gap-3">
                    <div className="w-10 h-10 rounded-full gradient-primary flex items-center justify-center">
                      <Bot className="w-6 h-6 text-white" />
                    </div>
                    <div className="bg-gray-100 rounded-2xl p-4">
                      <div className="flex gap-2">
                        <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0ms' }}></div>
                        <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '150ms' }}></div>
                        <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '300ms' }}></div>
                      </div>
                    </div>
                  </div>
                </div>
              )}
              <div ref={messagesEndRef} />
            </>
          )}
        </div>

        {/* Input Area */}
        <div className="border-t border-gray-200 p-4 bg-gray-50">
          <div className="flex items-end gap-3">
            <div className="flex-1">
              <textarea
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyPress={handleKeyPress}
                placeholder="What should I wear today?"
                rows="1"
                className="w-full px-4 py-3 rounded-xl border-2 border-gray-200 focus:border-purple-600 focus:outline-none resize-none transition-colors"
                style={{ maxHeight: '120px' }}
              />
            </div>
            <button
              onClick={handleSend}
              disabled={!input.trim()}
              className={`p-3 rounded-xl transition-all flex-shrink-0 ${
                input.trim()
                  ? 'gradient-primary text-white shadow-lg hover:shadow-xl transform hover:scale-105'
                  : 'bg-gray-200 text-gray-400 cursor-not-allowed'
              }`}
            >
              <Send className="w-6 h-6" />
            </button>
          </div>
        </div>
      </div>
    </div>
  )
}

export default Chatbot

