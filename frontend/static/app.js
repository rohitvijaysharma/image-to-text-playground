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

    const streamGeneration = async (promptData, onProgress, onImageComplete, onComplete, onError) => {
        const headers = {
            'Content-Type': 'application/json',
        };
        if (token) {
            headers['Authorization'] = `Bearer ${token}`;
        }

        console.log('Making request to /api/generate-stream with headers:', headers);
        const response = await fetch('/api/generate-stream', {
            method: 'POST',
            headers,
            body: JSON.stringify(promptData),
        });

        if (!response.ok) {
            if (response.status === 401) {
                logout();
            }
            throw new Error(`API request failed with status ${response.status}`);
        }

        const reader = response.body.getReader();
        const decoder = new TextDecoder();

        try {
            while (true) {
                const { done, value } = await reader.read();
                if (done) break;

                const chunk = decoder.decode(value);
                const lines = chunk.split('\n');

                for (const line of lines) {
                    if (line.startsWith('data: ')) {
                        try {
                            const data = JSON.parse(line.slice(6));
                            console.log('Received SSE data:', data);
                            
                            switch (data.type) {
                                case 'progress':
                                    onProgress(data);
                                    break;
                                case 'image_complete':
                                    onImageComplete(data);
                                    break;
                                case 'complete':
                                    onComplete(data);
                                    break;
                                case 'error':
                                    onError(data);
                                    break;
                                default:
                                    console.log('Unknown SSE data type:', data.type);
                            }
                        } catch (e) {
                            console.error('Failed to parse SSE data:', e, 'Raw line:', line);
                        }
                    }
                }
            }
        } finally {
            reader.releaseLock();
        }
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

    const updateProgress = (progress, currentStep, totalSteps) => {
        const progressFill = document.getElementById('progress-fill');
        const progressPercentage = document.getElementById('progress-percentage');
        const currentStepEl = document.getElementById('current-step');
        const totalStepsEl = document.getElementById('total-steps');
        
        if (progressFill) progressFill.style.width = `${progress}%`;
        if (progressPercentage) progressPercentage.textContent = `${Math.round(progress)}%`;
        if (currentStepEl) currentStepEl.textContent = currentStep;
        if (totalStepsEl) totalStepsEl.textContent = totalSteps;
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

    const updateModelStatus = async () => {
        try {
            const status = await fetchApi('/model-status');
            const statusIndicator = document.getElementById('model-status');
            if (statusIndicator) {
                statusIndicator.textContent = status.ready ? '🟢 Ready' : '🔴 Loading';
                statusIndicator.className = status.ready ? 'status-ready' : 'status-loading';
            }
        } catch (error) {
            console.error('Failed to fetch model status', error);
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
        updateModelStatus();
        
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
        show(document.getElementById('progress-container'));
        generateButton.disabled = true;
        
        const generatedImages = [];

        try {
            const num_images = parseInt(numImagesSlider.value, 10);
            const promptData = {
                prompt: promptInput.value,
                num_images_per_prompt: num_images,
            };

            console.log('Starting stream generation with:', promptData);
            await streamGeneration(
                promptData,
                // onProgress
                (data) => {
                    console.log('Progress:', data);
                    updateProgress(data.progress, data.step, data.total_steps);
                },
                // onImageComplete
                (data) => {
                    console.log('Image complete:', data);
                    generatedImages.push(data.image_path);
                    displayGeneratedImages(generatedImages);
                },
                // onComplete
                (data) => {
                    console.log('Generation complete:', data);
                    updateUserInfo();
                    updateHistory();
                },
                // onError
                (data) => {
                    console.error('Generation error:', data);
                    alert(`Generation failed: ${data.message}`);
                }
            );
        } catch (error) {
            console.error('Generation error:', error);
            alert(`Image generation failed: ${error.message}`);
        } finally {
            hide(spinnerContainer);
            hide(document.getElementById('progress-container'));
            show(imageDisplayArea);
            generateButton.disabled = false;
            updateProgress(0, 0, 30);
        }
    });

    // --- Initial Load ---
    const initializeAppSafely = async () => {
        if (token) {
            try {
                // Test if token is valid by making a simple API call
                await fetchApi('/model-status');
                initializeApp();
            } catch (error) {
                console.log('Token is invalid, showing login form');
                token = null;
                localStorage.removeItem(TOKEN_KEY);
                show(authContainer);
            }
        } else {
            show(authContainer);
        }
    };

    initializeAppSafely();
});
