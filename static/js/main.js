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
                            <button class="btn ${watchlistButtonClass} me-2" onclick="toggleWatchlist(${movie.id})">
                                <i class="${watchlistButtonIcon} me-1"></i> ${watchlistButtonText}
                            </button>
                            <button class="btn btn-outline-info me-2" onclick="shareMovie(${movie.id})">
                                <i class="fas fa-share-alt me-1"></i> Share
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
            
            <!-- Reviews Section -->
            <div class="reviews-section mt-4">
                <hr class="my-4">
                <h5><i class="fas fa-star text-warning me-2"></i>User Reviews</h5>
                
                <!-- Add Review Form -->
                <div class="add-review-form mb-4 p-3 bg-dark rounded">
                    <h6>Write a Review</h6>
                    <div class="row">
                        <div class="col-md-8">
                            <textarea class="form-control mb-2" id="reviewText-${movie.id}" placeholder="Share your thoughts about this movie..." rows="3" style="background-color: #222; border: 1px solid #555; color: white;"></textarea>
                        </div>
                        <div class="col-md-4">
                            <div class="star-rating mb-3">
                                <label class="text-light mb-2">Your Rating:</label>
                                <div class="stars" id="starRating-${movie.id}" data-rating="0">
                                    ${generateStarRating(0, true)}
                                </div>
                            </div>
                            <button class="btn btn-warning" onclick="submitReview(${movie.id})">
                                <i class="fas fa-paper-plane me-1"></i>Submit Review
                            </button>
                        </div>
                    </div>
                </div>
                
                <!-- Reviews List -->
                <div class="reviews-list" id="reviewsList-${movie.id}">
                    <div class="text-center">
                        <div class="spinner-border text-warning" role="status"></div>
                        <p class="mt-2">Loading reviews...</p>
                    </div>
                </div>
                
                <!-- All User Reviews Section -->
                <div class="all-reviews-section mt-4">
                    <h6><i class="fas fa-comments text-info me-2"></i>Community Reviews</h6>
                    <div id="communityReviews-${movie.id}" class="community-reviews-container">
                        <!-- Community reviews will be loaded here -->
                    </div>
                </div>
            </div>
        </div>
    `;
    
    // Load reviews after displaying movie details
    loadMovieReviews(movie.id);
    
    // Initialize star rating functionality
    initializeStarRating(movie.id);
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
            if (data.action === 'liked') {
                showToast('Movie liked!', 'success');
            } else {
                showToast('Movie unliked!', 'info');
            }
            
            // Update UI if we're showing this movie's details
            if (currentMovieData && currentMovieData.id === movieId) {
                currentMovieData.is_liked = data.action === 'liked';
                updateMovieButtons();
            }
        } else {
            showToast(data.error || 'Failed to update like status', 'error');
        }
    } catch (error) {
        console.error('Error toggling like:', error);
        showToast('Network error. Please try again.', 'error');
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
            if (data.action === 'added') {
                showToast('Movie added to watchlist!', 'success');
            } else {
                showToast('Movie removed from watchlist!', 'info');
            }
            
            // Update UI if we're showing this movie's details
            if (currentMovieData && currentMovieData.id === movieId) {
                currentMovieData.is_in_watchlist = data.action === 'added';
                updateMovieButtons();
            }
            
            // Refresh the page if we're on the watchlist page
            if (window.location.pathname === '/watchlist') {
                location.reload();
            }
        } else {
            showToast(data.error || 'Failed to update watchlist', 'error');
        }
    } catch (error) {
        console.error('Error toggling watchlist:', error);
        showToast('Network error. Please try again.', 'error');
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

// Review System Functions
function generateStarRating(rating, interactive = false) {
    let stars = '';
    for (let i = 1; i <= 5; i++) {
        const filled = i <= rating;
        const starClass = filled ? 'fas fa-star' : 'far fa-star';
        const textClass = filled ? 'text-warning' : 'text-secondary';
        stars += `<i class="${starClass} star ${textClass}" data-rating="${i}"></i>`;
    }
    return stars;
}

function initializeStarRating(movieId) {
    const starsContainer = document.getElementById(`starRating-${movieId}`);
    if (!starsContainer) return;
    
    const stars = starsContainer.querySelectorAll('.star');
    
    stars.forEach((star, index) => {
        star.addEventListener('mouseover', () => {
            highlightStars(starsContainer, index + 1);
        });
        
        star.addEventListener('click', () => {
            setMovieRating(starsContainer, index + 1);
        });
    });
    
    starsContainer.addEventListener('mouseleave', () => {
        const currentRating = parseInt(starsContainer.dataset.rating) || 0;
        highlightStars(starsContainer, currentRating);
    });
}

function highlightStars(container, rating) {
    const stars = container.querySelectorAll('.star');
    stars.forEach((star, index) => {
        if (index < rating) {
            star.className = 'fas fa-star star text-warning';
        } else {
            star.className = 'far fa-star star text-secondary';
        }
    });
}

function setMovieRating(container, rating) {
    container.dataset.rating = rating;
    highlightStars(container, rating);
}

async function loadMovieReviews(movieId) {
    try {
        const response = await fetch(`/api/movies/${movieId}/reviews`);
        const reviews = await response.json();
        
        const reviewsList = document.getElementById(`reviewsList-${movieId}`);
        if (!reviewsList) return;
        
        if (reviews.length === 0) {
            reviewsList.innerHTML = `
                <div class="text-center text-secondary py-4">
                    <i class="fas fa-comment-slash fa-2x mb-2"></i>
                    <p>No reviews yet. Be the first to review this movie!</p>
                </div>
            `;
            return;
        }
        
        const reviewsHtml = reviews.map(review => `
            <div class="review-item mb-3 p-3 border rounded" style="background-color: #1a1a1a; border-color: #444;">
                <div class="d-flex align-items-center mb-2">
                    <div class="review-user-avatar me-2">
                        ${review.user_profile_picture ? 
                            `<img src="/static/${review.user_profile_picture}" alt="${review.username}" class="rounded-circle" style="width: 35px; height: 35px; object-fit: cover;">` :
                            `<div class="rounded-circle bg-warning d-flex align-items-center justify-content-center" style="width: 35px; height: 35px; color: black;"><i class="fas fa-user"></i></div>`
                        }
                    </div>
                    <div class="flex-grow-1">
                        <h6 class="mb-0 text-warning">${review.username}</h6>
                        <div class="review-rating">
                            ${generateStarRating(review.rating)}
                            <span class="text-secondary ms-2">${new Date(review.timestamp).toLocaleDateString()}</span>
                        </div>
                    </div>
                    <button class="btn btn-sm btn-outline-info" onclick="viewUserProfile('${review.username}')">
                        <i class="fas fa-user"></i> View Profile
                    </button>
                </div>
                <p class="review-text text-light mb-0">${review.review_text || 'No review text provided.'}</p>
            </div>
        `).join('');
        
        reviewsList.innerHTML = reviewsHtml;
        
        // Also update the community reviews section
        const communityReviews = document.getElementById(`communityReviews-${movieId}`);
        if (communityReviews) {
            if (reviews.length === 0) {
                communityReviews.innerHTML = `
                    <div class="text-center text-secondary py-3">
                        <p class="mb-0">No community reviews yet. Be the first!</p>
                    </div>
                `;
            } else {
                // Show summary of all reviews
                const totalReviews = reviews.length;
                const avgRating = (reviews.reduce((sum, r) => sum + r.rating, 0) / totalReviews).toFixed(1);
                
                communityReviews.innerHTML = `
                    <div class="community-summary mb-3 p-2 bg-dark rounded">
                        <div class="row text-center">
                            <div class="col-4">
                                <div class="text-warning h5 mb-0">${avgRating}</div>
                                <small class="text-secondary">Average</small>
                            </div>
                            <div class="col-4">
                                <div class="text-info h5 mb-0">${totalReviews}</div>
                                <small class="text-secondary">Reviews</small>
                            </div>
                            <div class="col-4">
                                <div class="stars-small">
                                    ${generateStarRating(Math.round(avgRating))}
                                </div>
                            </div>
                        </div>
                    </div>
                    <div class="text-center">
                        <small class="text-secondary">Reviews from ROLLIT community members</small>
                    </div>
                `;
            }
        }
        
    } catch (error) {
        console.error('Error loading reviews:', error);
        const reviewsList = document.getElementById(`reviewsList-${movieId}`);
        if (reviewsList) {
            reviewsList.innerHTML = `
                <div class="text-center text-danger py-4">
                    <i class="fas fa-exclamation-triangle fa-2x mb-2"></i>
                    <p>Failed to load reviews. Please try again.</p>
                </div>
            `;
        }
        
        const communityReviews = document.getElementById(`communityReviews-${movieId}`);
        if (communityReviews) {
            communityReviews.innerHTML = `
                <div class="text-center text-danger py-3">
                    <p class="mb-0">Could not load community reviews.</p>
                </div>
            `;
        }
    }
}

async function submitReview(movieId) {
    const reviewText = document.getElementById(`reviewText-${movieId}`);
    const starsContainer = document.getElementById(`starRating-${movieId}`);
    
    if (!reviewText || !starsContainer) {
        showToast('Review form not found', 'error');
        return;
    }
    
    const rating = parseInt(starsContainer.dataset.rating) || 0;
    const text = reviewText.value.trim();
    
    // Get movie title from the current movie data
    const movieTitle = currentMovieData ? currentMovieData.title : 'Unknown Movie';
    
    if (rating === 0) {
        showToast('Please select a star rating', 'warning');
        return;
    }
    
    if (text.length < 5) {
        showToast('Please write a review with at least 5 characters', 'warning');
        return;
    }
    
    try {
        const response = await fetch('/api/submit_review', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                movie_id: movieId,
                movie_title: movieTitle,
                rating: rating,
                review_text: text
            })
        });
        
        const result = await response.json();
        
        if (response.ok) {
            showToast('Review submitted successfully!', 'success');
            reviewText.value = '';
            starsContainer.dataset.rating = '0';
            highlightStars(starsContainer, 0);
            // Reload reviews to show the new one
            setTimeout(() => loadMovieReviews(movieId), 500);
        } else {
            showToast(result.error || 'Failed to submit review', 'error');
        }
    } catch (error) {
        console.error('Error submitting review:', error);
        showToast('Network error. Please try again.', 'error');
    }
}

function viewUserProfile(username) {
    window.location.href = `/user/${username}`;
}

// Social Media Sharing Functions
function shareMovie(movieId) {
    if (!currentMovieData) {
        showToast('Movie data not available for sharing', 'error');
        return;
    }
    
    const movie = currentMovieData;
    showSocialShareModal(movie);
}

function showSocialShareModal(movie) {
    const posterUrl = movie.poster_path 
        ? `https://image.tmdb.org/t/p/w500${movie.poster_path}`
        : 'https://via.placeholder.com/500x750/333/fff?text=No+Poster';
    
    const shareUrl = `${window.location.origin}/movie/${movie.id}`;
    const shareText = `Check out "${movie.title}" on ROLLIT! 🎬\n\n${movie.overview ? movie.overview.substring(0, 150) + '...' : 'Amazing movie recommendation!'}`;
    const hashtags = 'ROLLIT,MovieRecommendation,Cinema';
    
    // Create share modal
    const modalHtml = `
        <div class="modal fade" id="shareModal" tabindex="-1">
            <div class="modal-dialog">
                <div class="modal-content bg-dark text-light">
                    <div class="modal-header border-secondary">
                        <h5 class="modal-title">
                            <i class="fas fa-share-alt text-warning me-2"></i>Share "${movie.title}"
                        </h5>
                        <button type="button" class="btn-close btn-close-white" data-bs-dismiss="modal"></button>
                    </div>
                    <div class="modal-body">
                        <div class="row mb-4">
                            <div class="col-4">
                                <img src="${posterUrl}" alt="${movie.title}" class="img-fluid rounded">
                            </div>
                            <div class="col-8">
                                <h6 class="text-warning">${movie.title}</h6>
                                <p class="text-secondary small mb-2">Rating: ${movie.vote_average ? movie.vote_average.toFixed(1) : 'N/A'}/10</p>
                                <p class="small">${movie.overview ? movie.overview.substring(0, 120) + '...' : 'Great movie recommendation!'}</p>
                            </div>
                        </div>
                        
                        <h6 class="mb-3">Share on social media:</h6>
                        <div class="share-buttons">
                            <button class="btn btn-primary me-2 mb-2" onclick="shareToFacebook('${shareUrl}', '${encodeURIComponent(shareText)}')">
                                <i class="fab fa-facebook-f me-2"></i>Facebook
                            </button>
                            <button class="btn btn-info me-2 mb-2" onclick="shareToTwitter('${shareUrl}', '${encodeURIComponent(shareText)}', '${hashtags}')">
                                <i class="fab fa-twitter me-2"></i>Twitter
                            </button>
                            <button class="btn btn-success me-2 mb-2" onclick="shareToWhatsApp('${encodeURIComponent(shareText)}', '${shareUrl}')">
                                <i class="fab fa-whatsapp me-2"></i>WhatsApp
                            </button>
                            <button class="btn btn-secondary me-2 mb-2" onclick="shareToLinkedIn('${shareUrl}', '${encodeURIComponent(shareText)}')">
                                <i class="fab fa-linkedin me-2"></i>LinkedIn
                            </button>
                            <button class="btn btn-danger me-2 mb-2" onclick="shareToReddit('${shareUrl}', '${encodeURIComponent(movie.title)}')">
                                <i class="fab fa-reddit me-2"></i>Reddit
                            </button>
                            <button class="btn btn-dark me-2 mb-2" onclick="shareToTelegram('${encodeURIComponent(shareText)}', '${shareUrl}')">
                                <i class="fab fa-telegram me-2"></i>Telegram
                            </button>
                            <button class="btn btn-gradient me-2 mb-2" onclick="shareToInstagramStory(${movie.id}, '${encodeURIComponent(movie.title)}')" style="background: linear-gradient(45deg, #833ab4, #fd1d1d, #fcb045); color: white;">
                                <i class="fab fa-instagram me-2"></i>Instagram Story
                            </button>
                        </div>
                        
                        <hr class="border-secondary my-4">
                        
                        <h6 class="mb-3">Copy link to share:</h6>
                        <div class="input-group">
                            <input type="text" class="form-control bg-secondary text-light border-secondary" 
                                   id="shareUrlInput" value="${shareUrl}" readonly>
                            <button class="btn btn-warning" onclick="copyShareLink()">
                                <i class="fas fa-copy me-1"></i>Copy
                            </button>
                        </div>
                        
                        <div class="mt-3">
                            <small class="text-secondary">
                                <i class="fas fa-info-circle me-1"></i>
                                Share this movie recommendation with your friends and discover movies together!
                            </small>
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
    
    // Add modal to page
    document.body.insertAdjacentHTML('beforeend', modalHtml);
    
    // Show modal
    const modal = new bootstrap.Modal(document.getElementById('shareModal'));
    modal.show();
}

function shareToFacebook(url, text) {
    const shareUrl = `https://www.facebook.com/sharer/sharer.php?u=${encodeURIComponent(url)}&quote=${text}`;
    window.open(shareUrl, '_blank', 'width=600,height=400');
}

function shareToTwitter(url, text, hashtags) {
    const shareUrl = `https://twitter.com/intent/tweet?url=${encodeURIComponent(url)}&text=${text}&hashtags=${hashtags}`;
    window.open(shareUrl, '_blank', 'width=600,height=400');
}

function shareToWhatsApp(text, url) {
    const shareUrl = `https://wa.me/?text=${text}%20${encodeURIComponent(url)}`;
    window.open(shareUrl, '_blank');
}

function shareToLinkedIn(url, text) {
    const shareUrl = `https://www.linkedin.com/sharing/share-offsite/?url=${encodeURIComponent(url)}&summary=${text}`;
    window.open(shareUrl, '_blank', 'width=600,height=400');
}

function shareToReddit(url, title) {
    const shareUrl = `https://reddit.com/submit?url=${encodeURIComponent(url)}&title=${title}`;
    window.open(shareUrl, '_blank', 'width=600,height=400');
}

function shareToTelegram(text, url) {
    const shareUrl = `https://t.me/share/url?url=${encodeURIComponent(url)}&text=${text}`;
    window.open(shareUrl, '_blank');
}

function shareToInstagramStory(movieId, movieTitle) {
    // Show loading state
    showToast('Generating Instagram Story image...', 'info');
    
    // Generate and download the story image
    const downloadUrl = `/api/generate-story/${movieId}`;
    
    // Create temporary link and trigger download
    const link = document.createElement('a');
    link.href = downloadUrl;
    link.download = `${movieTitle}_story.jpg`;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    
    // Show success message with instructions
    setTimeout(() => {
        showToast('Story image downloaded! Upload it to your Instagram Story.', 'success');
        
        // Show Instagram instructions modal
        showInstagramInstructions(movieTitle);
    }, 1000);
}

function showInstagramInstructions(movieTitle) {
    const instructionsHtml = `
        <div class="modal fade" id="instagramInstructionsModal" tabindex="-1">
            <div class="modal-dialog">
                <div class="modal-content bg-dark text-light">
                    <div class="modal-header border-secondary">
                        <h5 class="modal-title">
                            <i class="fab fa-instagram text-warning me-2"></i>Share to Instagram Story
                        </h5>
                        <button type="button" class="btn-close btn-close-white" data-bs-dismiss="modal"></button>
                    </div>
                    <div class="modal-body">
                        <div class="text-center mb-4">
                            <i class="fab fa-instagram fa-3x text-warning mb-3"></i>
                            <h6 class="text-warning">Your story image for "${movieTitle}" is ready!</h6>
                        </div>
                        
                        <div class="steps">
                            <h6 class="mb-3">Follow these steps:</h6>
                            <div class="step-item d-flex align-items-start mb-3">
                                <span class="badge bg-warning text-dark me-3 mt-1">1</span>
                                <div>
                                    <strong>Open Instagram app</strong><br>
                                    <small class="text-secondary">Tap the camera icon or swipe right from your feed</small>
                                </div>
                            </div>
                            <div class="step-item d-flex align-items-start mb-3">
                                <span class="badge bg-warning text-dark me-3 mt-1">2</span>
                                <div>
                                    <strong>Add your story image</strong><br>
                                    <small class="text-secondary">Tap the gallery icon and select the downloaded image</small>
                                </div>
                            </div>
                            <div class="step-item d-flex align-items-start mb-3">
                                <span class="badge bg-warning text-dark me-3 mt-1">3</span>
                                <div>
                                    <strong>Share your story</strong><br>
                                    <small class="text-secondary">Add any text or stickers you want, then tap "Share"</small>
                                </div>
                            </div>
                        </div>
                        
                        <div class="alert alert-warning mt-4">
                            <i class="fas fa-lightbulb me-2"></i>
                            <strong>Pro tip:</strong> Tag @rollit.movie in your story to share your recommendations with other movie lovers!
                        </div>
                    </div>
                    <div class="modal-footer border-secondary">
                        <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Got it!</button>
                        <a href="instagram://story-camera" class="btn btn-warning">
                            <i class="fab fa-instagram me-2"></i>Open Instagram
                        </a>
                    </div>
                </div>
            </div>
        </div>
    `;
    
    // Remove existing modal if any
    const existingModal = document.getElementById('instagramInstructionsModal');
    if (existingModal) {
        existingModal.remove();
    }
    
    // Add modal to page
    document.body.insertAdjacentHTML('beforeend', instructionsHtml);
    
    // Show modal
    const modal = new bootstrap.Modal(document.getElementById('instagramInstructionsModal'));
    modal.show();
}

function copyShareLink() {
    const input = document.getElementById('shareUrlInput');
    input.select();
    input.setSelectionRange(0, 99999); // For mobile devices
    
    try {
        document.execCommand('copy');
        showToast('Link copied to clipboard!', 'success');
    } catch (err) {
        // Fallback for modern browsers
        navigator.clipboard.writeText(input.value).then(() => {
            showToast('Link copied to clipboard!', 'success');
        }).catch(() => {
            showToast('Failed to copy link', 'error');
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
window.submitReview = submitReview;
window.viewUserProfile = viewUserProfile;
