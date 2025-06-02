/**
 * Instagram Story Generation for ROLLIT
 * Creates movie posters with "Just watched this 👀" heading
 */

// Instagram Story Generation
function generateStory(movieId) {
    // Show loading indicator
    const btn = event.target.closest('.action-btn');
    const originalHTML = btn.innerHTML;
    btn.innerHTML = '<i class="fas fa-spinner fa-spin"></i>';
    btn.disabled = true;
    
    // Create a temporary link to download the story image
    const downloadLink = document.createElement('a');
    downloadLink.href = `/api/generate-story/${movieId}`;
    downloadLink.download = `movie_story_${movieId}.jpg`;
    downloadLink.style.display = 'none';
    
    document.body.appendChild(downloadLink);
    downloadLink.click();
    document.body.removeChild(downloadLink);
    
    // Show success message
    showToast('Instagram story generated! Ready to share: "Just watched this 👀"', 'success');
    
    // Reset button
    setTimeout(() => {
        btn.innerHTML = originalHTML;
        btn.disabled = false;
    }, 2000);
}

// Enhanced toast notification function
function showToast(message, type = 'success') {
    // Remove existing toasts
    const existingToasts = document.querySelectorAll('.rollit-toast');
    existingToasts.forEach(toast => toast.remove());
    
    const toast = document.createElement('div');
    toast.className = `rollit-toast toast-${type}`;
    toast.innerHTML = `
        <div class="toast-content">
            <i class="fas ${type === 'success' ? 'fa-check-circle' : 'fa-exclamation-circle'}"></i>
            <span>${message}</span>
        </div>
    `;
    
    // Toast styles
    toast.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        background: ${type === 'success' ? 'linear-gradient(135deg, #28a745, #20c997)' : 'linear-gradient(135deg, #dc3545, #fd7e14)'};
        color: white;
        padding: 15px 20px;
        border-radius: 10px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.2);
        z-index: 10000;
        animation: slideInRight 0.4s ease-out;
        max-width: 350px;
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    `;
    
    document.body.appendChild(toast);
    
    // Auto remove toast
    setTimeout(() => {
        toast.style.animation = 'slideOutRight 0.4s ease-out';
        setTimeout(() => {
            if (toast.parentNode) {
                document.body.removeChild(toast);
            }
        }, 400);
    }, 4000);
}

// Initialize toast animations CSS
function initializeToastStyles() {
    if (document.getElementById('toast-styles')) return;
    
    const style = document.createElement('style');
    style.id = 'toast-styles';
    style.textContent = `
        .toast-content {
            display: flex;
            align-items: center;
            gap: 10px;
        }
        
        .toast-content i {
            font-size: 18px;
        }
        
        @keyframes slideInRight {
            from { 
                transform: translateX(100%);
                opacity: 0;
            }
            to { 
                transform: translateX(0);
                opacity: 1;
            }
        }
        
        @keyframes slideOutRight {
            from { 
                transform: translateX(0);
                opacity: 1;
            }
            to { 
                transform: translateX(100%);
                opacity: 0;
            }
        }
        
        .action-btn.instagram-btn {
            background: linear-gradient(45deg, #f09433 0%,#e6683c 25%,#dc2743 50%,#cc2366 75%,#bc1888 100%);
            color: white;
            transition: all 0.3s ease;
        }
        
        .action-btn.instagram-btn:hover {
            transform: scale(1.1);
            box-shadow: 0 4px 15px rgba(188, 24, 136, 0.4);
        }
    `;
    document.head.appendChild(style);
}

// Initialize when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    initializeToastStyles();
    
    // Add Instagram buttons to existing movie cards
    addInstagramButtons();
});

// Add Instagram story buttons to movie cards
function addInstagramButtons() {
    const posterActions = document.querySelectorAll('.poster-actions');
    
    posterActions.forEach(actions => {
        // Check if Instagram button already exists
        if (actions.querySelector('.instagram-btn')) return;
        
        // Get movie ID from parent element
        const moviePoster = actions.closest('.movie-poster');
        const movieId = extractMovieId(moviePoster);
        
        if (movieId) {
            const instagramBtn = document.createElement('button');
            instagramBtn.className = 'action-btn instagram-btn';
            instagramBtn.onclick = (e) => {
                e.stopPropagation();
                generateStory(movieId);
            };
            instagramBtn.title = 'Share to Instagram Story';
            instagramBtn.innerHTML = '<i class="fab fa-instagram"></i>';
            
            actions.appendChild(instagramBtn);
        }
    });
}

// Extract movie ID from movie poster element
function extractMovieId(posterElement) {
    // Try to extract from onclick attribute
    const onclickAttr = posterElement.getAttribute('onclick');
    if (onclickAttr) {
        const match = onclickAttr.match(/showMovieDetails\((\d+)\)/);
        if (match) return match[1];
    }
    
    // Try to extract from data attributes
    return posterElement.dataset.movieId || null;
}

// Enhanced movie details with Instagram sharing
function enhanceMovieDetails() {
    const originalShowMovieDetails = window.showMovieDetails;
    
    window.showMovieDetails = function(movieId) {
        // Call original function
        if (originalShowMovieDetails) {
            originalShowMovieDetails(movieId);
        }
        
        // Add Instagram share button to modal if it exists
        setTimeout(() => {
            const modal = document.querySelector('.movie-modal, #movieModal');
            if (modal && !modal.querySelector('.instagram-share-btn')) {
                addInstagramButtonToModal(modal, movieId);
            }
        }, 100);
    };
}

// Add Instagram button to movie detail modal
function addInstagramButtonToModal(modal, movieId) {
    const modalActions = modal.querySelector('.modal-actions, .movie-actions');
    if (!modalActions) return;
    
    const instagramBtn = document.createElement('button');
    instagramBtn.className = 'btn btn-instagram instagram-share-btn';
    instagramBtn.style.cssText = `
        background: linear-gradient(45deg, #f09433 0%,#e6683c 25%,#dc2743 50%,#cc2366 75%,#bc1888 100%);
        color: white;
        border: none;
        padding: 10px 20px;
        border-radius: 25px;
        margin: 5px;
        transition: all 0.3s ease;
    `;
    instagramBtn.onclick = () => generateStory(movieId);
    instagramBtn.innerHTML = '<i class="fab fa-instagram me-2"></i>Share Story';
    
    modalActions.appendChild(instagramBtn);
}

// Initialize enhanced functionality
enhanceMovieDetails();