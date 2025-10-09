// Authentication utility functions
class AuthManager {
    static checkAuth() {
        const currentUser = localStorage.getItem('currentUser');
        const userToken = localStorage.getItem('userToken');
        
        if (!currentUser || !userToken) {
            window.location.href = 'auth.html';
            return false;
        }
        return true;
    }
    
    static getCurrentUser() {
        const userData = localStorage.getItem('userData');
        return userData ? JSON.parse(userData) : null;
    }
    
    static logout() {
        if (confirm('Are you sure you want to logout?')) {
            localStorage.removeItem('currentUser');
            localStorage.removeItem('userToken');
            localStorage.removeItem('userData');
            window.location.href = 'auth.html';
        }
    }
    
    static addLogoutButton() {
        // Don't add if already exists
        if (document.getElementById('logoutButton')) return;
        
        const header = document.querySelector('header') || document.querySelector('nav');
        if (!header) return;
        
        const logoutBtn = document.createElement('button');
        logoutBtn.id = 'logoutButton';
        logoutBtn.innerHTML = '🚪 Logout';
        logoutBtn.style.cssText = `
            position: absolute;
            top: 20px;
            right: 20px;
            background: rgba(255, 255, 255, 0.1);
            border: 1px solid rgba(255, 255, 255, 0.3);
            color: white;
            padding: 8px 16px;
            border-radius: 8px;
            cursor: pointer;
            backdrop-filter: blur(10px);
            transition: all 0.3s ease;
            font-size: 14px;
            z-index: 1000;
        `;
        
        logoutBtn.onclick = AuthManager.logout;
        logoutBtn.onmouseover = function() {
            this.style.background = 'rgba(255, 255, 255, 0.2)';
        };
        logoutBtn.onmouseout = function() {
            this.style.background = 'rgba(255, 255, 255, 0.1)';
        };
        
        header.style.position = 'relative';
        header.appendChild(logoutBtn);
    }
    
    static updateWelcomeMessage() {
        const user = AuthManager.getCurrentUser();
        if (!user) return;
        
        const headerP = document.querySelector('header p');
        if (headerP && user.full_name) {
            const originalText = headerP.textContent;
            if (!originalText.includes('Welcome')) {
                headerP.textContent = `Welcome back, ${user.full_name}! ${originalText}`;
            }
        }
    }
    
    static initializePage() {
        // Check authentication
        if (!AuthManager.checkAuth()) return false;
        
        // Add UI elements
        AuthManager.addLogoutButton();
        AuthManager.updateWelcomeMessage();
        
        return true;
    }
}

// Auto-initialize authentication on page load
document.addEventListener('DOMContentLoaded', function() {
    // Skip auth check for auth.html page
    if (window.location.pathname.includes('auth.html')) return;
    
    AuthManager.initializePage();
});

// Make currentUser available globally for other scripts
window.getCurrentUsername = function() {
    const user = AuthManager.getCurrentUser();
    return user ? user.username : 'anonymous';
};

window.getCurrentUserData = function() {
    return AuthManager.getCurrentUser();
};