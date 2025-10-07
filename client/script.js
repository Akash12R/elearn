// Enhanced BeyondChats Learning Hub Script
// Configuration
const CONFIG = {
  API_BASE_URL: 'http://localhost:8080',
  APP_NAME: 'BeyondChats Learning Hub',
  VERSION: '2.0.0'
};

// Load backend manager
document.addEventListener('DOMContentLoaded', () => {
  // Dynamically load backend manager if not already loaded
  if (!window.backendManager) {
    const script = document.createElement('script');
    script.src = 'backend-manager.js';
    script.onload = () => {
      console.log('✅ Backend manager loaded');
    };
    document.head.appendChild(script);
  }
});

// Utility functions
const Utils = {
  // Format file size
  formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
  },

  // Format date
  formatDate(date) {
    return new Date(date).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });
  },

  // Debounce function
  debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
      const later = () => {
        clearTimeout(timeout);
        func(...args);
      };
      clearTimeout(timeout);
      timeout = setTimeout(later, wait);
    };
  },

  // Show notification
  showNotification(message, type = 'info', duration = 3000) {
    // Create notification element
    const notification = document.createElement('div');
    notification.className = `notification notification-${type}`;
    notification.style.cssText = `
      position: fixed;
      top: 20px;
      right: 20px;
      background: ${type === 'success' ? 'var(--accent-color)' : type === 'error' ? 'var(--danger-color)' : 'var(--primary-color)'};
      color: white;
      padding: 1rem 1.5rem;
      border-radius: 8px;
      box-shadow: var(--shadow-lg);
      z-index: 1000;
      animation: slideInRight 0.3s ease;
      max-width: 300px;
      font-size: 0.9rem;
      font-weight: 500;
    `;
    
    notification.innerHTML = `
      <div style="display: flex; align-items: center; gap: 0.5rem;">
        <span>${type === 'success' ? '✅' : type === 'error' ? '❌' : 'ℹ️'}</span>
        <span>${message}</span>
      </div>
    `;
    
    document.body.appendChild(notification);
    
    // Auto remove
    setTimeout(() => {
      notification.style.animation = 'slideOutRight 0.3s ease';
      setTimeout(() => {
        if (notification.parentNode) {
          notification.parentNode.removeChild(notification);
        }
      }, 300);
    }, duration);
  },

  // Check if backend is accessible
  async checkBackendHealth() {
    try {
      const response = await fetch(`${CONFIG.API_BASE_URL}/api/health`, {
        method: 'GET',
        timeout: 5000
      });
      return response.ok;
    } catch (error) {
      return false;
    }
  }
};

// Page navigation with analytics
function navigateToPage(page) {
  // Store navigation in localStorage for analytics
  const navigation = JSON.parse(localStorage.getItem('navigationHistory') || '[]');
  navigation.push({
    from: window.location.pathname,
    to: page,
    timestamp: Date.now()
  });
  
  // Keep only last 50 navigations
  if (navigation.length > 50) {
    navigation.splice(0, navigation.length - 50);
  }
  
  localStorage.setItem('navigationHistory', JSON.stringify(navigation));
  
  // Navigate
  window.location.href = page;
}

// Session management
const SessionManager = {
  init() {
    this.updateLastVisit();
    this.trackPageView();
  },

  updateLastVisit() {
    const now = Date.now();
    const lastVisit = localStorage.getItem('lastVisit');
    
    if (lastVisit) {
      const timeDiff = now - parseInt(lastVisit);
      const hoursDiff = Math.floor(timeDiff / (1000 * 60 * 60));
      
      if (hoursDiff >= 24) {
        Utils.showNotification('Welcome back! You haven\'t visited in a while.', 'info');
      }
    } else {
      Utils.showNotification('Welcome to BeyondChats Learning Hub!', 'success');
    }
    
    localStorage.setItem('lastVisit', now.toString());
  },

  trackPageView() {
    const pageViews = JSON.parse(localStorage.getItem('pageViews') || '{}');
    const currentPage = window.location.pathname;
    
    pageViews[currentPage] = (pageViews[currentPage] || 0) + 1;
    localStorage.setItem('pageViews', JSON.stringify(pageViews));
  },

  getStats() {
    const pageViews = JSON.parse(localStorage.getItem('pageViews') || '{}');
    const navigationHistory = JSON.parse(localStorage.getItem('navigationHistory') || '[]');
    
    return {
      totalPageViews: Object.values(pageViews).reduce((a, b) => a + b, 0),
      uniquePagesVisited: Object.keys(pageViews).length,
      totalNavigations: navigationHistory.length,
      mostVisitedPage: Object.entries(pageViews).sort(([,a], [,b]) => b - a)[0]?.[0] || 'None'
    };
  }
};

// Backend API helper
const API = {
  async request(endpoint, options = {}) {
    const url = `${CONFIG.API_BASE_URL}${endpoint}`;
    
    try {
      const response = await fetch(url, {
        headers: {
          'Content-Type': 'application/json',
          ...options.headers
        },
        ...options
      });

      if (!response.ok) {
        throw new Error(`HTTP ${response.status}: ${response.statusText}`);
      }

      return await response.json();
    } catch (error) {
      console.error('API Request failed:', error);
      throw error;
    }
  },

  // PDF related APIs
  async getPdfs() {
    return this.request('/api/pdfs');
  },

  async uploadPdf(file) {
    const formData = new FormData();
    formData.append('file', file);
    
    return fetch(`${CONFIG.API_BASE_URL}/api/pdfs/upload`, {
      method: 'POST',
      body: formData
    });
  },

  // Chatbot API
  async askChatbot(question) {
    return this.request('/api/chatbot/ask', {
      method: 'POST',
      body: JSON.stringify({ question })
    });
  },

  // Quiz API
  async generateQuiz(pdfName) {
    return this.request('/api/quiz/generate', {
      method: 'POST',
      body: JSON.stringify({ pdfName })
    });
  }
};

// Initialize application
document.addEventListener('DOMContentLoaded', () => {
  console.log(`🚀 ${CONFIG.APP_NAME} v${CONFIG.VERSION} initialized`);
  
  // Initialize modules
  SessionManager.init();
  
  // Add keyboard shortcuts
  document.addEventListener('keydown', (e) => {
    // Alt + H = Home
    if (e.altKey && e.key === 'h') {
      e.preventDefault();
      navigateToPage('index.html');
    }
    
    // Alt + C = Chatbot
    if (e.altKey && e.key === 'c') {
      e.preventDefault();
      navigateToPage('chatbot.html');
    }
    
    // Alt + N = Notes
    if (e.altKey && e.key === 'n') {
      e.preventDefault();
      navigateToPage('notes.html');
    }
    
    // Alt + Q = Quiz
    if (e.altKey && e.key === 'q') {
      e.preventDefault();
      navigateToPage('quiz.html');
    }
  });
});

// Add CSS animations
const style = document.createElement('style');
style.textContent = `
  @keyframes slideInRight {
    from { transform: translateX(100%); opacity: 0; }
    to { transform: translateX(0); opacity: 1; }
  }
  
  @keyframes slideOutRight {
    from { transform: translateX(0); opacity: 1; }
    to { transform: translateX(100%); opacity: 0; }
  }
  
  /* Loading spinner */
  .spinner {
    border: 2px solid #f3f3f3;
    border-top: 2px solid var(--primary-color);
    border-radius: 50%;
    width: 20px;
    height: 20px;
    animation: spin 1s linear infinite;
  }
  
  @keyframes spin {
    0% { transform: rotate(0deg); }
    100% { transform: rotate(360deg); }
  }
`;
document.head.appendChild(style);

// Backend connection test function
async function testBackendConnection() {
  const statusEl = document.getElementById('connection-status');
  if (!statusEl) return;
  
  statusEl.style.background = '#fef3cd';
  statusEl.style.color = '#856404';
  statusEl.textContent = 'Testing connection...';
  
  try {
    const response = await fetch('http://localhost:8080/api/health');
    const data = await response.json();
    
    statusEl.style.background = '#d1f2eb';
    statusEl.style.color = '#0c5460';
    statusEl.innerHTML = `✅ Connected! Backend v${data.version} - Status: ${data.status}`;
  } catch (error) {
    statusEl.style.background = '#f8d7da';
    statusEl.style.color = '#721c24';
    statusEl.innerHTML = `❌ Connection Failed: ${error.message}<br><small>Make sure the backend is running on port 8080</small>`;
  }
}

// Auto-test connection when page loads
document.addEventListener('DOMContentLoaded', () => {
  setTimeout(testBackendConnection, 1000);
});

// Export for global access
window.BeyondChats = {
  CONFIG,
  Utils,
  SessionManager,
  API,
  navigateToPage
};