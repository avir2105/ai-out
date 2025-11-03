const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

class ApiService {
  // Auth endpoints
  async register(userData) {
    const response = await fetch(`${API_BASE_URL}/api/auth/register`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(userData),
    });
    
    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to register user');
    }
    
    return response.json();
  }

  async login(email, password) {
    const response = await fetch(`${API_BASE_URL}/api/auth/login`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ email, password }),
    });
    
    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to login');
    }
    
    return response.json();
  }

  async createUser(userData) {
    const response = await fetch(`${API_BASE_URL}/api/auth/create-user`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(userData),
    });
    
    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to create user');
    }
    
    return response.json();
  }

  async getUser(userId) {
    const response = await fetch(`${API_BASE_URL}/api/auth/user/${userId}`);
    
    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to fetch user');
    }
    
    return response.json();
  }

  // Wardrobe endpoints
  async getWardrobeItems(userId) {
    const response = await fetch(`${API_BASE_URL}/api/wardrobe/user/${userId}`);
    
    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to fetch wardrobe items');
    }
    
    return response.json();
  }

  async deleteWardrobeItem(itemId) {
    const response = await fetch(`${API_BASE_URL}/api/wardrobe/item/${itemId}`, {
      method: 'DELETE',
    });
    
    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to delete item');
    }
    
    return response.json();
  }

  async searchWardrobe(userId, query) {
    const response = await fetch(
      `${API_BASE_URL}/api/wardrobe/search?user_id=${userId}&query=${encodeURIComponent(query)}`
    );
    
    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to search wardrobe');
    }
    
    return response.json();
  }

  // Upload endpoints
  async uploadImage(userId, file) {
    const formData = new FormData();
    formData.append('user_id', userId);
    formData.append('file', file);

    const response = await fetch(`${API_BASE_URL}/api/upload/image`, {
      method: 'POST',
      body: formData,
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to upload image');
    }

    return response.json();
  }

  async uploadImageManual(userId, file, metadata) {
    const formData = new FormData();
    formData.append('user_id', userId);
    formData.append('file', file);
    formData.append('category', metadata.category);
    formData.append('color', metadata.color);
    formData.append('style', metadata.style);
    
    // Add occasions as separate form fields
    metadata.occasion.forEach(occ => {
      formData.append('occasion', occ);
    });

    const response = await fetch(`${API_BASE_URL}/api/upload/image/manual`, {
      method: 'POST',
      body: formData,
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to upload image manually');
    }

    return response.json();
  }

  async uploadBatchImages(userId, files) {
    const formData = new FormData();
    formData.append('user_id', userId);
    
    files.forEach((file) => {
      formData.append('files', file);
    });

    const response = await fetch(`${API_BASE_URL}/api/upload/batch`, {
      method: 'POST',
      body: formData,
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to upload images');
    }

    return response.json();
  }

  async updateItemMetadata(itemId, metadata) {
    const formData = new FormData();
    
    if (metadata.category) formData.append('category', metadata.category);
    if (metadata.color) formData.append('color', metadata.color);
    if (metadata.style) formData.append('style', metadata.style);
    if (metadata.occasion) {
      metadata.occasion.forEach(occ => formData.append('occasion', occ));
    }

    const response = await fetch(`${API_BASE_URL}/api/upload/item/${itemId}/metadata`, {
      method: 'PUT',
      body: formData,
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to update item metadata');
    }

    return response.json();
  }

  // Chatbot endpoints
  async sendMessage(userId, message, chatHistory = [], sessionId = null) {
    const response = await fetch(`${API_BASE_URL}/api/chatbot/chat`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        user_id: userId,
        message: message,
        session_id: sessionId,
        chat_history: chatHistory,
      }),
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to send message');
    }

    return response.json();
  }

  async streamMessage(userId, message, chatHistory = []) {
    const response = await fetch(`${API_BASE_URL}/api/chatbot/chat/stream`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        user_id: userId,
        message: message,
        chat_history: chatHistory,
      }),
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to stream message');
    }

    return response;
  }

  async clearChatHistory(userId) {
    const response = await fetch(`${API_BASE_URL}/api/chatbot/history/${userId}`, {
      method: 'DELETE',
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to clear chat history');
    }

    return response.json();
  }
}

export const apiService = new ApiService();
export default apiService;

