import { createContext, useContext, useState, useEffect } from 'react'

const AppContext = createContext()

export const useApp = () => {
  const context = useContext(AppContext)
  if (!context) {
    throw new Error('useApp must be used within AppProvider')
  }
  return context
}

export const AppProvider = ({ children }) => {
  const [user, setUser] = useState(null)
  const [wardrobe, setWardrobe] = useState([])
  const [isAuthenticated, setIsAuthenticated] = useState(false)
  const [chatHistory, setChatHistory] = useState([])

  // Load user data from localStorage on mount
  useEffect(() => {
    const savedUser = localStorage.getItem('user')
    const savedWardrobe = localStorage.getItem('wardrobe')
    const savedChatHistory = localStorage.getItem('chatHistory')
    
    if (savedUser) {
      setUser(JSON.parse(savedUser))
      setIsAuthenticated(true)
    }
    if (savedWardrobe) {
      setWardrobe(JSON.parse(savedWardrobe))
    }
    if (savedChatHistory) {
      setChatHistory(JSON.parse(savedChatHistory))
    }
  }, [])

  // Save user data to localStorage when it changes
  useEffect(() => {
    if (user) {
      localStorage.setItem('user', JSON.stringify(user))
    }
  }, [user])

  useEffect(() => {
    localStorage.setItem('wardrobe', JSON.stringify(wardrobe))
  }, [wardrobe])

  useEffect(() => {
    localStorage.setItem('chatHistory', JSON.stringify(chatHistory))
  }, [chatHistory])

  const login = (userData) => {
    setUser(userData)
    setIsAuthenticated(true)
  }

  const logout = () => {
    setUser(null)
    setIsAuthenticated(false)
    setWardrobe([])
    setChatHistory([])
    localStorage.clear()
  }

  const addToWardrobe = (item) => {
    // Normalize backend response: item_id -> id
    const newItem = {
      ...item,
      id: item.item_id || item.id || `${item.category?.charAt(0).toUpperCase()}${wardrobe.length + 1}`,
      addedAt: item.created_at || new Date().toISOString()
    }
    setWardrobe([...wardrobe, newItem])
    return newItem
  }

  const removeFromWardrobe = (itemId) => {
    setWardrobe(wardrobe.filter(item => item.id !== itemId && item.item_id !== itemId))
  }

  const updateWardrobeItem = (itemId, updates) => {
    setWardrobe(wardrobe.map(item => 
      (item.id === itemId || item.item_id === itemId) ? { ...item, ...updates } : item
    ))
  }

  const addChatMessage = (message) => {
    setChatHistory(prevHistory => [...prevHistory, message])
  }

  const clearChatHistory = () => {
    setChatHistory([])
  }

  const value = {
    user,
    setUser,
    wardrobe,
    setWardrobe,
    isAuthenticated,
    chatHistory,
    login,
    logout,
    addToWardrobe,
    removeFromWardrobe,
    updateWardrobeItem,
    addChatMessage,
    clearChatHistory
  }

  return <AppContext.Provider value={value}>{children}</AppContext.Provider>
}

