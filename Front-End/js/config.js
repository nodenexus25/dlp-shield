// API Configuration
const API_CONFIG = {
    // Determine base URL based on environment
    BASE_URL: window.location.hostname === 'localhost' 
        ? 'http://127.0.0.1:8000' 
        : '/api',
    
    // API endpoints
    ENDPOINTS: {
        SCAN: '/scan',
        SCAN_DETAILS: '/scan',
        SCANS: '/scans',
        ALERTS: '/alerts',
        LOGIN_LOGS: '/login-logs',
        FAKE_DOCS: '/fake-documents',
        LEAKED_DATA: '/leaked-data',
        LEAKED_DATA_LOG: '/leaked-data-log',
        DELETION_REQUESTS: '/deletion-requests',
        VERIFY_DOCUMENT: '/verify-document',
        LOG_LOGIN: '/log-login-attempt',
        SEND_ALERT: '/send-alert',
        HEALTH: '/health'
    },
    
    // Helper function to build full URL
    getUrl: function(endpoint) {
        return this.BASE_URL + this.ENDPOINTS[endpoint];
    },
    
    // Helper function for API calls with error handling
    async fetch(endpoint, options = {}) {
        const url = typeof endpoint === 'string' && endpoint.startsWith('http') 
            ? endpoint 
            : this.getUrl(endpoint);
            
        const defaultOptions = {
            headers: {
                'Content-Type': 'application/json',
                ...options.headers
            }
        };
        
        // Don't set Content-Type for FormData
        if (options.body instanceof FormData) {
            delete defaultOptions.headers['Content-Type'];
        }
        
        const finalOptions = { ...defaultOptions, ...options };
        
        try {
            const response = await fetch(url, finalOptions);
            
            if (!response.ok) {
                throw new Error(`HTTP ${response.status}: ${response.statusText}`);
            }
            
            const contentType = response.headers.get('content-type');
            if (contentType && contentType.includes('application/json')) {
                return await response.json();
            }
            
            return await response.text();
        } catch (error) {
            console.error('API call failed:', error);
            throw error;
        }
    }
};

// Export for use in other files
window.API_CONFIG = API_CONFIG;