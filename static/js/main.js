// Main JavaScript functionality for ROLLIT

// Global variables
let currentMovieData = null;

// Initialize the app when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    initializeApp();
});

function initializeApp() {
    // Add smooth scrolling to movie rows
    setupMovieRowScrolling();
    
    // Setup any required event listeners
    setupGlobalEventListeners();
}

function setupMovieRowScrolling() {
    const movieRows = document.querySelectorAll('.movie-scroll');
    
    movieRows.forEach(row => {
        // Add mouse wheel horizontal scrolling
        row.addEventListener('wheel', function(e) {
            if (e.deltaY !== 0) {
                e.preventDefault();
                this.scrollLeft += e.deltaY;
            }
        });
    });
}

function setupGlobalEventListeners() {
    // Close flash messages after 5 seconds
    setTimeout(() => {
        const alerts = document.querySelectorAll('.alert');
        alerts.forEach(alert => {
            const bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        });
    }, 5000);
}

// Movie Details Modal Functions
async function showMovieDetails(movieId) {
    if (!movieId) return;
    
    try {
        // Show loading state
        const modal = new bootstrap.Modal(document.getElementById('movieModal'));
        const modalTitle = document.getElementById('movieModalTitle');
        const modalBody = document.getElementById('movieModalBody');
        
        modalTitle.textContent = 'Loading...';
        modalBody.innerHTML = '<div class="text-center"><div class="spinner-border text-warning" role="status"></div></div>';
        modal.show();
        
        // Fetch movie details
        const response = await fetch(`/api/movie_details/${movieId}`);
        const data = await response.json();
        
        if (response.ok) {
            currentMovieData = data;
            displayMovieDetails(data);
        } else {
            showMovieError(data.error || 'Failed to load movie details');
        }
    } catch (error) {
        console.error('Error fetching movie details:', error);
        showMovieError('Network error. Please try again.');
    }
}

function displayMovieDetails(movie) {
    const modalTitle = document.getElementById('movieModalTitle');
    const modalBody = document.getElementById('movieModalBody');
    
    modalTitle.textContent = movie.title;
    
    const posterUrl = movie.poster_path 
        ? `https://image.tmdb.org/t/p/w500${movie.poster_path}`
        : 'https://via.placeholder.com/300x450/333/fff?text=No+Poster';
    
    const backdropUrl = movie.backdrop_path 
        ? `https://image.tmdb.org/t/p/w1280${movie.backdrop_path}`
        : '';
    
    const releaseYear = movie.release_date ? movie.release_date.substring(0, 4) : 'N/A';
    const runtime = movie.runtime ? `${movie.runtime} min` : 'N/A';
    const genres = movie.genres ? movie.genres.map(g => g.name).join(', ') : 'N/A';
    const director = movie.director || 'N/A';
    const cast = movie.cast ? movie.cast.slice(0, 5).map(c => c.name).join(', ') : 'N/A';
    const countries = movie.production_countries ? movie.production_countries.map(c => c.name).join(', ') : 'N/A';
    const productionCompany = movie.production_companies && movie.production_companies.length > 0 
        ? movie.production_companies[0].name 
        : 'N/A';
    
    // Limit overview to one sentence
    const overview = movie.overview 
        ? movie.overview.split('.')[0] + '.' 
        : 'No overview available.';
    
    const likeButtonClass = movie.is_liked ? 'btn-danger' : 'btn-outline-danger';
    const likeButtonText = movie.is_liked ? 'Liked' : 'Like';
    const likeButtonIcon = movie.is_liked ? 'fas fa-heart' : 'far fa-heart';
    
    const watchlistButtonClass = movie.is_in_watchlist ? 'btn-success' : 'btn-outline-success';
    const watchlistButtonText = movie.is_in_watchlist ? 'In Watchlist' : 'Add to Watchlist';
    const watchlistButtonIcon = movie.is_in_watchlist ? 'fas fa-check' : 'fas fa-plus';
    
    modalBody.innerHTML = `
        <div class="movie-details">
            ${backdropUrl ? `<div class="movie-backdrop" style="background-image: url('${backdropUrl}'); height: 200px; background-size: cover; background-position: center; border-radius: 10px; margin-bottom: 1.5rem;"></div>` : ''}
            
            <div class="row">
                <div class="col-md-4">
                    <img src="${posterUrl}" alt="${movie.title}" class="img-fluid rounded" style="width: 100%; max-width: 300px;">
                </div>
                <div class="col-md-8">
                    <div class="movie-info">
                        <h4 class="text-warning mb-3">${movie.title}</h4>
                        
                        <div class="movie-meta mb-3">
                            <span class="badge bg-secondary me-2">${releaseYear}</span>
                            <span class="badge bg-secondary me-2">${runtime}</span>
                            <span class="badge bg-warning text-dark">
                                <i class="fas fa-star"></i> ${movie.vote_average ? movie.vote_average.toFixed(1) : 'N/A'}
                            </span>
                        </div>
                        
                        <div class="movie-actions mb-3">
                            <button class="btn ${likeButtonClass} me-2" onclick="toggleLike(${movie.id})">
                                <i class="${likeButtonIcon} me-1"></i> ${likeButtonText}
                            </button>
                            <button class="btn ${watchlistButtonClass}" onclick="toggleWatchlist(${movie.id})">
                                <i class="${watchlistButtonIcon} me-1"></i> ${watchlistButtonText}
                            </button>
                        </div>
                        
                        <div class="movie-details-info">
                            <p><strong>Overview:</strong></p>
                            <p class="text-light mb-3">${overview}</p>
                            
                            <div class="row">
                                <div class="col-sm-6">
                                    <p><strong>Genre:</strong> ${genres}</p>
                                    <p><strong>Director:</strong> ${director}</p>
                                    <p><strong>Production:</strong> ${productionCompany}</p>
                                </div>
                                <div class="col-sm-6">
                                    <p><strong>Top Cast:</strong> ${cast}</p>
                                    <p><strong>Runtime:</strong> ${runtime}</p>
                                    <p><strong>Country:</strong> ${countries}</p>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    `;
}

function showMovieError(message) {
    const modalBody = document.getElementById('movieModalBody');
    modalBody.innerHTML = `
        <div class="text-center text-danger p-4">
            <i class="fas fa-exclamation-triangle fa-3x mb-3"></i>
            <h5>Error</h5>
            <p>${message}</p>
        </div>
    `;
}

// Like/Unlike Movie Functions
async function likeMovie(movieId) {
    try {
        const response = await fetch('/api/like_movie', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ movie_id: movieId })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            showToast('Movie liked successfully!', 'success');
            // Update UI if we're showing this movie's details
            if (currentMovieData && currentMovieData.id === movieId) {
                currentMovieData.is_liked = true;
                updateMovieButtons();
            }
        } else {
            showToast(data.error || 'Failed to like movie', 'error');
        }
    } catch (error) {
        console.error('Error liking movie:', error);
        showToast('Network error. Please try again.', 'error');
    }
}

async function toggleLike(movieId) {
    if (currentMovieData && currentMovieData.is_liked) {
        // If already liked, we could implement unlike functionality here
        showToast('Movie is already in your liked list!', 'info');
    } else {
        await likeMovie(movieId);
    }
}

// Watchlist Functions
async function addToWatchlist(movieId) {
    try {
        const response = await fetch('/api/add_to_watchlist', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ movie_id: movieId })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            showToast('Movie added to watchlist!', 'success');
            // Update UI if we're showing this movie's details
            if (currentMovieData && currentMovieData.id === movieId) {
                currentMovieData.is_in_watchlist = true;
                updateMovieButtons();
            }
        } else {
            showToast(data.error || 'Failed to add to watchlist', 'error');
        }
    } catch (error) {
        console.error('Error adding to watchlist:', error);
        showToast('Network error. Please try again.', 'error');
    }
}

async function removeFromWatchlist(movieId) {
    try {
        const response = await fetch('/api/remove_from_watchlist', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ movie_id: movieId })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            showToast('Movie removed from watchlist!', 'success');
            // Update UI if we're showing this movie's details
            if (currentMovieData && currentMovieData.id === movieId) {
                currentMovieData.is_in_watchlist = false;
                updateMovieButtons();
            }
            // Refresh the page if we're on the watchlist page
            if (window.location.pathname === '/watchlist') {
                location.reload();
            }
        } else {
            showToast(data.error || 'Failed to remove from watchlist', 'error');
        }
    } catch (error) {
        console.error('Error removing from watchlist:', error);
        showToast('Network error. Please try again.', 'error');
    }
}

async function toggleWatchlist(movieId) {
    if (currentMovieData && currentMovieData.is_in_watchlist) {
        await removeFromWatchlist(movieId);
    } else {
        await addToWatchlist(movieId);
    }
}

// Update movie buttons in the modal
function updateMovieButtons() {
    if (!currentMovieData) return;
    
    // Update the modal content to reflect current state
    displayMovieDetails(currentMovieData);
}

// Toast notification function
function showToast(message, type = 'info') {
    // Create toast element
    const toastContainer = document.querySelector('.flash-messages') || createToastContainer();
    
    const toastId = 'toast-' + Date.now();
    const toastClass = type === 'error' ? 'danger' : type;
    
    const toastHTML = `
        <div id="${toastId}" class="alert alert-${toastClass} alert-dismissible fade show" role="alert">
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        </div>
    `;
    
    toastContainer.insertAdjacentHTML('beforeend', toastHTML);
    
    // Auto-dismiss after 3 seconds
    setTimeout(() => {
        const toastElement = document.getElementById(toastId);
        if (toastElement) {
            const bsAlert = new bootstrap.Alert(toastElement);
            bsAlert.close();
        }
    }, 3000);
}

function createToastContainer() {
    const container = document.createElement('div');
    container.className = 'flash-messages';
    document.body.appendChild(container);
    return container;
}

// Utility Functions
function formatRuntime(minutes) {
    if (!minutes) return 'N/A';
    const hours = Math.floor(minutes / 60);
    const mins = minutes % 60;
    return hours > 0 ? `${hours}h ${mins}m` : `${mins}m`;
}

function formatReleaseDate(dateString) {
    if (!dateString) return 'N/A';
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', { 
        year: 'numeric', 
        month: 'long', 
        day: 'numeric' 
    });
}

// Share Functions
async function shareMovie(movieId, movieTitle) {
    try {
        showShareModal(movieId, movieTitle);
    } catch (error) {
        console.error('Share error:', error);
        showToast('Failed to open share options', 'error');
    }
}

function showShareModal(movieId, movieTitle) {
    const modalHTML = `
        <div class="modal fade" id="shareModal" tabindex="-1">
            <div class="modal-dialog">
                <div class="modal-content comic-modal">
                    <div class="modal-header">
                        <h5 class="modal-title">Share "${movieTitle}"</h5>
                        <button type="button" class="btn-close btn-close-white" data-bs-dismiss="modal"></button>
                    </div>
                    <div class="modal-body">
                        <div class="share-options">
                            <h6>Customize Your Recommendation Card</h6>
                            
                            <div class="mb-3">
                                <label for="cardStyle" class="form-label">Card Style</label>
                                <select class="form-select" id="cardStyle">
                                    <option value="default">Classic ROLLIT</option>
                                    <option value="minimal">Minimal</option>
                                    <option value="cinematic">Cinematic</option>
                                    <option value="neon">Neon Glow</option>
                                </select>
                            </div>
                            
                            <div class="mb-3">
                                <label for="customMessage" class="form-label">Personal Message (Optional)</label>
                                <textarea class="form-control" id="customMessage" rows="3" 
                                    placeholder="Add your personal recommendation message..."></textarea>
                            </div>
                            
                            <div class="share-preview">
                                <h6>Share Options</h6>
                                <div class="share-buttons">
                                    <button class="btn btn-primary me-2" onclick="generateAndShare(${movieId})">
                                        <i class="fas fa-share"></i> Generate Shareable Card
                                    </button>
                                    <button class="btn btn-outline-primary me-2" onclick="quickShare(${movieId}, '${movieTitle}')">
                                        <i class="fas fa-link"></i> Quick Share
                                    </button>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    `;
    
    // Remove existing modal if any
    const existingModal = document.getElementById('shareModal');
    if (existingModal) {
        existingModal.remove();
    }
    
    // Add modal to body
    document.body.insertAdjacentHTML('beforeend', modalHTML);
    
    // Show modal
    const modal = new bootstrap.Modal(document.getElementById('shareModal'));
    modal.show();
}

async function generateAndShare(movieId) {
    try {
        const cardStyle = document.getElementById('cardStyle').value;
        const customMessage = document.getElementById('customMessage').value;
        
        showToast('Generating shareable card...', 'info');
        
        const response = await fetch('/api/generate_card', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            credentials: 'same-origin',
            body: JSON.stringify({
                movie_id: movieId,
                card_style: cardStyle,
                custom_message: customMessage
            })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            // Hide share modal
            const modal = bootstrap.Modal.getInstance(document.getElementById('shareModal'));
            modal.hide();
            
            // Show success with share URL
            showShareSuccessModal(data.share_url, data.movie.title);
        } else {
            showToast(data.error || 'Failed to generate card', 'error');
        }
    } catch (error) {
        console.error('Generate card error:', error);
        showToast('Failed to generate shareable card', 'error');
    }
}

function showShareSuccessModal(shareUrl, movieTitle) {
    const modalHTML = `
        <div class="modal fade" id="shareSuccessModal" tabindex="-1">
            <div class="modal-dialog">
                <div class="modal-content comic-modal">
                    <div class="modal-header">
                        <h5 class="modal-title">Card Generated Successfully!</h5>
                        <button type="button" class="btn-close btn-close-white" data-bs-dismiss="modal"></button>
                    </div>
                    <div class="modal-body">
                        <div class="text-center mb-3">
                            <i class="fas fa-check-circle text-success fa-3x mb-2"></i>
                            <p>Your shareable recommendation card for "<strong>${movieTitle}</strong>" is ready!</p>
                        </div>
                        
                        <div class="share-url-container mb-3">
                            <label class="form-label">Share URL:</label>
                            <div class="input-group">
                                <input type="text" class="form-control" id="shareUrl" value="${shareUrl}" readonly>
                                <button class="btn btn-outline-secondary" onclick="copyShareUrl()">
                                    <i class="fas fa-copy"></i> Copy
                                </button>
                            </div>
                        </div>
                        
                        <div class="share-actions text-center">
                            <button class="btn btn-primary me-2" onclick="openShareCard('${shareUrl}')">
                                <i class="fas fa-external-link-alt"></i> View Card
                            </button>
                            <button class="btn btn-success me-2" onclick="shareOnSocial('twitter', '${shareUrl}', '${movieTitle}')">
                                <i class="fab fa-twitter"></i> Twitter
                            </button>
                            <button class="btn btn-primary me-2" onclick="shareOnSocial('facebook', '${shareUrl}', '${movieTitle}')">
                                <i class="fab fa-facebook"></i> Facebook
                            </button>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    `;
    
    // Remove existing modal if any
    const existingModal = document.getElementById('shareSuccessModal');
    if (existingModal) {
        existingModal.remove();
    }
    
    document.body.insertAdjacentHTML('beforeend', modalHTML);
    const modal = new bootstrap.Modal(document.getElementById('shareSuccessModal'));
    modal.show();
}

function copyShareUrl() {
    const shareUrlInput = document.getElementById('shareUrl');
    shareUrlInput.select();
    navigator.clipboard.writeText(shareUrlInput.value).then(() => {
        showToast('Share URL copied to clipboard!', 'success');
    });
}

function openShareCard(url) {
    window.open(url, '_blank');
}

function shareOnSocial(platform, url, movieTitle) {
    let shareUrl;
    const text = `Check out my movie recommendation: ${movieTitle}`;
    
    switch(platform) {
        case 'twitter':
            shareUrl = `https://twitter.com/intent/tweet?text=${encodeURIComponent(text)}&url=${encodeURIComponent(url)}`;
            break;
        case 'facebook':
            shareUrl = `https://www.facebook.com/sharer/sharer.php?u=${encodeURIComponent(url)}`;
            break;
        default:
            return;
    }
    
    window.open(shareUrl, '_blank');
}

function quickShare(movieId, movieTitle) {
    // Quick share without customization
    const shareUrl = `${window.location.origin}/share/card/${movieId}`;
    
    if (navigator.share) {
        navigator.share({
            title: `Movie Recommendation: ${movieTitle}`,
            text: `Check out this movie recommendation from ROLLIT!`,
            url: shareUrl
        });
    } else {
        // Fallback to copy link
        navigator.clipboard.writeText(shareUrl).then(() => {
            showToast('Share link copied to clipboard!', 'success');
            const modal = bootstrap.Modal.getInstance(document.getElementById('shareModal'));
            modal.hide();
        });
    }
}

// Export functions for use in other scripts
window.showMovieDetails = showMovieDetails;
window.likeMovie = likeMovie;
window.addToWatchlist = addToWatchlist;
window.removeFromWatchlist = removeFromWatchlist;
window.toggleLike = toggleLike;
window.toggleWatchlist = toggleWatchlist;
window.shareMovie = shareMovie;
