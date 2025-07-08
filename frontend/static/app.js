document.addEventListener('DOMContentLoaded', () => {
    // --- Constants ---
    const TOKEN_KEY = 'flux_token';

    // --- DOM Elements ---
    // Auth
    const authContainer = document.getElementById('auth-container');
    const loginFormContainer = document.getElementById('login-form-container');
    const signupFormContainer = document.getElementById('signup-form-container');
    const loginForm = document.getElementById('login-form');
    const signupForm = document.getElementById('signup-form');
    const showSignup = document.getElementById('show-signup');
    const showLogin = document.getElementById('show-login');

    // App UI
    const appContainer = document.getElementById('app-container');
    const usernameSpan = document.getElementById('user-email');
    const creditBalanceSpan = document.getElementById('user-credits');
    const logoutBtn = document.getElementById('logout-btn');

    // Image Generation
    const promptForm = document.getElementById('prompt-form');
    const promptInput = document.getElementById('prompt-input');
    const numImagesSlider = document.getElementById('num-images-slider');
    const numImagesValue = document.getElementById('num-images-value');
    const generationCostSpan = document.getElementById('generation-cost');
    const generateButton = document.getElementById('generate-button');
    
    // Image Display
    const imageDisplayArea = document.getElementById('image-display-area');
    const mainImage = document.getElementById('main-image');
    const thumbnailContainer = document.getElementById('options-grid'); // Using the correct ID from HTML

    // History
    const historyGrid = document.getElementById('history-grid');

    // Loaders
    const spinnerContainer = document.getElementById('spinner-container');

    // --- State ---
    let token = localStorage.getItem(TOKEN_KEY);
    let costPerImage = 10;

    // --- API Functions ---
    const fetchApi = async (endpoint, options = {}) => {
        const headers = {
            'Content-Type': 'application/json',
            ...options.headers,
        };
        if (token) {
            headers['Authorization'] = `Bearer ${token}`;
        }
        const response = await fetch(`/api${endpoint}`, { ...options, headers });
        if (!response.ok) {
            if (response.status === 401) {
                logout();
            }
            throw new Error(`API request failed with status ${response.status}`);
        }
        return response.json();
    };

    const getImageUrl = (path) => `/generated_images/${path}`;

    // --- UI Update Functions ---
    const show = (el) => {
        if (el) {
            el.style.display = ''; // Resets to default (block, flex, etc.)
            el.classList.remove('hidden');
        }
    };
    const hide = (el) => {
        if (el) {
            el.style.display = 'none';
            el.classList.add('hidden');
        }
    };

    const updateCost = () => {
        const numImages = parseInt(numImagesSlider.value, 10);
        numImagesValue.textContent = numImages;
        generationCostSpan.textContent = costPerImage * numImages;
    };
    
    const setMainImage = (src) => {
        mainImage.src = src;
        show(imageDisplayArea);
    };

    const displayGeneratedImages = (imagePaths) => {
        thumbnailContainer.innerHTML = '';
        if (imagePaths && imagePaths.length > 0) {
            setMainImage(getImageUrl(imagePaths[0]));
            imagePaths.forEach((path, index) => {
                const thumbnail = document.createElement('img');
                thumbnail.className = 'thumbnail'; // New class for styling consistency
                thumbnail.src = getImageUrl(path);
                thumbnail.alt = `Thumbnail ${index + 1}`;
                thumbnail.addEventListener('click', () => {
                    setMainImage(getImageUrl(path));
                    document.querySelectorAll('#options-grid .thumbnail').forEach(el => el.classList.remove('active'));
                    thumbnail.classList.add('active');
                });
                thumbnailContainer.appendChild(thumbnail);
            });
            if(thumbnailContainer.firstChild) {
                thumbnailContainer.firstChild.classList.add('active');
            }
        }
    };

    // --- Main Logic ---
    const updateUserInfo = async () => {
        try {
            const user = await fetchApi('/auth/users/me');
            usernameSpan.textContent = user.email;
            creditBalanceSpan.textContent = user.credits;
        } catch (error) {
            console.error('Failed to fetch user info', error);
            logout();
        }
    };

    const updateHistory = async () => {
        try {
            const history = await fetchApi('/history');
            historyGrid.innerHTML = '';
            history.forEach(item => {
                if (item && item.prompt_text && item.images && item.images.length > 0) {
                    const historyItem = document.createElement('div');
                    historyItem.className = 'history-item';

                    const promptEl = document.createElement('p');
                    promptEl.textContent = item.prompt_text;
                    
                    const imageGrid = document.createElement('div');
                    imageGrid.className = 'history-image-grid';

                    item.images.forEach(image => {
                        if(image.image_path) {
                            const img = document.createElement('img');
                            img.src = getImageUrl(image.image_path);
                            img.className = 'history-image-icon';
                            imageGrid.appendChild(img);
                        }
                    });

                    historyItem.appendChild(promptEl);
                    historyItem.appendChild(imageGrid);

                    historyItem.addEventListener('click', () => {
                        promptInput.value = item.prompt_text;
                        displayGeneratedImages(item.images.map(img => img.image_path));
                    });
                    historyGrid.appendChild(historyItem);
                }
            });
        } catch (error) {
            console.error('Error fetching or processing history:', error);
        }
    };
    
    const initializeApp = () => {
        hide(authContainer);
        show(appContainer);
        show(imageDisplayArea);

        updateUserInfo();
        updateHistory();
        
        fetchApi('/cost').then(data => {
            costPerImage = data.cost_per_image;
            updateCost();
        }).catch(e => console.error("Could not fetch cost", e));
    };
    
    const logout = () => {
        token = null;
        localStorage.removeItem(TOKEN_KEY);
        hide(appContainer);
        show(authContainer);
    };

    // --- Event Listeners ---
    showSignup.addEventListener('click', (e) => {
        e.preventDefault();
        hide(loginFormContainer);
        show(signupFormContainer);
    });

    showLogin.addEventListener('click', (e) => {
        e.preventDefault();
        hide(signupFormContainer);
        show(loginFormContainer);
    });

    loginForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const formData = new FormData(loginForm);
        const username = formData.get('login-email');
        const password = formData.get('login-password');
        
        try {
            const data = await fetchApi('/auth/token', {
                 method: 'POST',
                 headers: {'Content-Type': 'application/x-www-form-urlencoded'},
                 body: new URLSearchParams({username, password})
            });
            if (data.access_token) {
                token = data.access_token;
                localStorage.setItem(TOKEN_KEY, token);
                initializeApp();
            } else {
                alert('Login failed. Please check your credentials.');
            }
        } catch (error) {
            alert('Login failed. An error occurred.');
        }
    });

    signupForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const formData = new FormData(signupForm);
        const email = formData.get('signup-email');
        const password = formData.get('signup-password');
        try {
            await fetchApi('/auth/signup', {
                method: 'POST',
                body: JSON.stringify({ email, password }),
            });
            alert('Signup successful! Please log in.');
            showLogin.click();
        } catch (error) {
            alert('Signup failed. The username may already be taken.');
        }
    });

    logoutBtn.addEventListener('click', logout);

    numImagesSlider.addEventListener('input', updateCost);
    
    promptForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        if (!promptInput.value) return;

        hide(imageDisplayArea);
        show(spinnerContainer);
        generateButton.disabled = true;

        try {
            const num_images = parseInt(numImagesSlider.value, 10);
            const data = await fetchApi('/generate', {
                method: 'POST',
                body: JSON.stringify({
                    prompt: promptInput.value,
                    num_images_per_prompt: num_images,
                }),
            });
            displayGeneratedImages(data.images.map(img => img.image_path));
            updateUserInfo(); 
            updateHistory(); 
        } catch (error) {
            alert('Image generation failed.');
        } finally {
            hide(spinnerContainer);
            show(imageDisplayArea);
            generateButton.disabled = false;
        }
    });

    // --- Initial Load ---
    if (token) {
        initializeApp();
    } else {
        show(authContainer);
    }
});
