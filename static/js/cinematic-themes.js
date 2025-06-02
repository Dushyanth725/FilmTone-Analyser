/**
 * Cinematic Theme Manager for ROLLIT
 * Handles dynamic background themes and visual effects
 */

class CinematicThemeManager {
    constructor() {
        this.currentTheme = null;
        this.transitionDuration = 800;
        this.particleCount = 30;
        this.initializeThemeManager();
    }

    initializeThemeManager() {
        // Create cinematic background elements
        this.createBackgroundElements();
        
        // Initialize particle system
        this.initializeParticles();
        
        // Set up event listeners
        this.setupEventListeners();
        
        console.log('Cinematic Theme Manager initialized');
    }

    createBackgroundElements() {
        // Create main background container
        if (!document.querySelector('.cinematic-background')) {
            const backgroundDiv = document.createElement('div');
            backgroundDiv.className = 'cinematic-background';
            document.body.insertBefore(backgroundDiv, document.body.firstChild);
        }

        // Create overlay container
        if (!document.querySelector('.cinematic-overlay')) {
            const overlayDiv = document.createElement('div');
            overlayDiv.className = 'cinematic-overlay';
            document.body.insertBefore(overlayDiv, document.body.firstChild);
        }
    }

    initializeParticles() {
        const particlesContainer = document.createElement('div');
        particlesContainer.className = 'particles';
        document.body.appendChild(particlesContainer);

        for (let i = 0; i < this.particleCount; i++) {
            this.createParticle(particlesContainer);
        }
    }

    createParticle(container) {
        const particle = document.createElement('div');
        particle.className = 'particle';
        
        // Random positioning
        particle.style.left = Math.random() * 100 + '%';
        particle.style.animationDelay = Math.random() * 6 + 's';
        particle.style.animationDuration = (Math.random() * 3 + 3) + 's';
        
        container.appendChild(particle);
    }

    applyTheme(themeData) {
        const background = document.querySelector('.cinematic-background');
        const overlay = document.querySelector('.cinematic-overlay');
        
        if (!background || !overlay) return;

        // Apply theme-specific styling
        if (themeData.backdrop_url) {
            this.applyBackdropTheme(background, themeData);
        } else if (themeData.gradient) {
            this.applyGradientTheme(background, themeData);
        }

        // Update overlay
        overlay.style.background = themeData.overlay || 'rgba(0, 0, 0, 0.3)';
        
        // Update CSS custom properties
        this.updateCSSVariables(themeData);
        
        // Update particle colors
        this.updateParticleColors(themeData.accent_color || '#ff6b9d');
        
        this.currentTheme = themeData;
    }

    applyBackdropTheme(element, themeData) {
        element.style.backgroundImage = `linear-gradient(${themeData.overlay}), url('${themeData.backdrop_url}')`;
        element.style.backgroundSize = 'cover';
        element.style.backgroundPosition = 'center';
        element.style.backgroundAttachment = 'fixed';
        element.style.filter = themeData.filters || 'brightness(0.8) contrast(1.1)';
    }

    applyGradientTheme(element, themeData) {
        element.style.background = themeData.gradient;
        element.style.backgroundSize = '400% 400%';
        element.style.filter = themeData.filters || 'brightness(0.8) contrast(1.1)';
        
        // Add animation class for gradient themes
        element.classList.add('animated-gradient');
    }

    updateCSSVariables(themeData) {
        const root = document.documentElement;
        
        if (themeData.colors && themeData.colors.length > 0) {
            root.style.setProperty('--theme-primary', themeData.colors[0]);
            if (themeData.colors.length > 1) {
                root.style.setProperty('--theme-secondary', themeData.colors[1]);
            }
        }
        
        root.style.setProperty('--theme-accent', themeData.accent_color || '#ff6b9d');
        root.style.setProperty('--theme-overlay', themeData.overlay || 'rgba(0, 0, 0, 0.3)');
        root.style.setProperty('--theme-text-shadow', themeData.text_shadow || '1px 1px 2px rgba(0, 0, 0, 0.7)');
    }

    updateParticleColors(accentColor) {
        const particles = document.querySelectorAll('.particle');
        particles.forEach(particle => {
            particle.style.background = accentColor;
            particle.style.boxShadow = `0 0 6px ${accentColor}`;
        });
    }

    setupEventListeners() {
        // Theme switching on movie hover
        document.addEventListener('mouseenter', (e) => {
            if (e.target.closest('.movie-card')) {
                this.handleMovieHover(e.target.closest('.movie-card'));
            }
        }, true);

        // Reset theme on mouse leave
        document.addEventListener('mouseleave', (e) => {
            if (e.target.closest('.movie-card')) {
                this.resetToMainTheme();
            }
        }, true);

        // Handle resize events
        window.addEventListener('resize', () => {
            this.handleResize();
        });
    }

    handleMovieHover(movieCard) {
        const movieData = this.extractMovieDataFromCard(movieCard);
        if (movieData && movieData.backdrop_path) {
            const hoverTheme = {
                backdrop_url: `https://image.tmdb.org/t/p/w1280${movieData.backdrop_path}`,
                overlay: 'rgba(0, 0, 0, 0.6)',
                filters: 'blur(1px) brightness(0.6) contrast(1.3)',
                accent_color: this.extractAccentColorFromGenres(movieData.genres)
            };
            
            this.applyTheme(hoverTheme);
        }
    }

    extractMovieDataFromCard(movieCard) {
        // Extract movie data from data attributes or other sources
        const movieId = movieCard.dataset.movieId;
        const backdropPath = movieCard.dataset.backdropPath;
        const genres = movieCard.dataset.genres;
        
        return {
            id: movieId,
            backdrop_path: backdropPath,
            genres: genres ? JSON.parse(genres) : []
        };
    }

    extractAccentColorFromGenres(genres) {
        if (!genres || genres.length === 0) return '#ff6b9d';
        
        const genreColors = {
            'action': '#ff4444',
            'horror': '#660000',
            'romance': '#ff6b9d',
            'comedy': '#f39c12',
            'science fiction': '#00d4ff',
            'fantasy': '#8e44ad',
            'thriller': '#2c3e50',
            'drama': '#7f8c8d',
            'adventure': '#27ae60'
        };
        
        const primaryGenre = genres[0].name.toLowerCase();
        return genreColors[primaryGenre] || '#ff6b9d';
    }

    resetToMainTheme() {
        if (this.currentTheme) {
            setTimeout(() => {
                this.applyTheme(this.currentTheme);
            }, 300);
        }
    }

    handleResize() {
        // Recalculate particle positions on resize
        const particles = document.querySelectorAll('.particle');
        particles.forEach(particle => {
            particle.style.left = Math.random() * 100 + '%';
        });
    }

    // Genre-specific theme presets
    getGenreTheme(genreName) {
        const themes = {
            'action': {
                gradient: 'linear-gradient(135deg, #1a1a1a 0%, #ff4444 50%, #000000 100%)',
                accent_color: '#ff4444',
                overlay: 'rgba(255, 68, 68, 0.1)'
            },
            'horror': {
                gradient: 'linear-gradient(135deg, #0f0f0f 0%, #660000 50%, #000000 100%)',
                accent_color: '#660000',
                overlay: 'rgba(102, 0, 0, 0.2)'
            },
            'romance': {
                gradient: 'linear-gradient(135deg, #2d1b2e 0%, #ff6b9d 50%, #c44569 100%)',
                accent_color: '#ff6b9d',
                overlay: 'rgba(255, 107, 157, 0.15)'
            },
            'comedy': {
                gradient: 'linear-gradient(135deg, #f39c12 0%, #e74c3c 50%, #f1c40f 100%)',
                accent_color: '#f39c12',
                overlay: 'rgba(243, 156, 18, 0.1)'
            },
            'sci-fi': {
                gradient: 'linear-gradient(135deg, #0c2340 0%, #00d4ff 30%, #4834d4 100%)',
                accent_color: '#00d4ff',
                overlay: 'rgba(0, 212, 255, 0.1)'
            }
        };
        
        return themes[genreName.toLowerCase()] || themes['action'];
    }

    // Mood-based theme switching
    switchToMoodTheme(mood) {
        const moodThemes = {
            'happy': this.getGenreTheme('comedy'),
            'sad': this.getGenreTheme('drama'),
            'excited': this.getGenreTheme('action'),
            'romantic': this.getGenreTheme('romance'),
            'mysterious': this.getGenreTheme('thriller')
        };
        
        const theme = moodThemes[mood.toLowerCase()] || this.getGenreTheme('action');
        this.applyTheme(theme);
    }

    // Time-based theme enhancement
    applyTimeBasedFilter() {
        const hour = new Date().getHours();
        const background = document.querySelector('.cinematic-background');
        
        if (!background) return;
        
        let timeFilter = '';
        if (hour >= 6 && hour < 12) {
            timeFilter = 'brightness(1.1) contrast(1.05)';
        } else if (hour >= 12 && hour < 17) {
            timeFilter = 'brightness(1) contrast(1)';
        } else if (hour >= 17 && hour < 21) {
            timeFilter = 'brightness(0.9) contrast(1.1)';
        } else {
            timeFilter = 'brightness(0.8) contrast(1.2)';
        }
        
        const currentFilter = background.style.filter || '';
        background.style.filter = `${currentFilter} ${timeFilter}`;
    }
}

// Initialize theme manager when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    window.cinematicThemeManager = new CinematicThemeManager();
    
    // Apply initial theme if available
    if (window.initialThemeData) {
        window.cinematicThemeManager.applyTheme(window.initialThemeData);
    }
    
    // Apply time-based filtering
    window.cinematicThemeManager.applyTimeBasedFilter();
});

// Export for use in other modules
if (typeof module !== 'undefined' && module.exports) {
    module.exports = CinematicThemeManager;
}