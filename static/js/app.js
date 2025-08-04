// YouTube Transcript API Frontend JavaScript

document.addEventListener('DOMContentLoaded', function() {
    // Initialize the application
    initializeApp();
});

function initializeApp() {
    // Get DOM elements
    const apiForm = document.getElementById('apiForm');
    const listTranscriptsBtn = document.getElementById('listTranscriptsBtn');
    const getFullTranscriptBtn = document.getElementById('getFullTranscriptBtn');
    const videoInput = document.getElementById('videoInput');
    const languagesInput = document.getElementById('languagesInput');
    const preserveFormatting = document.getElementById('preserveFormatting');
    const separatorInput = document.getElementById('separatorInput');
    const includeTimestamps = document.getElementById('includeTimestamps');
    const escapeSpecialChars = document.getElementById('escapeSpecialChars');
    const responseOutput = document.getElementById('responseOutput');
    const loadingSpinner = document.getElementById('loadingSpinner');

    // Add event listeners
    if (apiForm) {
        apiForm.addEventListener('submit', handleGetTranscript);
    }
    
    if (listTranscriptsBtn) {
        listTranscriptsBtn.addEventListener('click', handleListTranscripts);
    }
    
    if (getFullTranscriptBtn) {
        getFullTranscriptBtn.addEventListener('click', handleGetFullTranscript);
    }

    // Add sample data button functionality
    addSampleDataButtons();
    
    // Initialize tab switching
    initializeTabSwitching();
}

function handleGetTranscript(event) {
    event.preventDefault();
    
    const videoInput = document.getElementById('videoInput').value.trim();
    const languagesInput = document.getElementById('languagesInput').value.trim();
    const preserveFormatting = document.getElementById('preserveFormatting').checked;

    if (!videoInput) {
        showError('Please enter a YouTube video URL or ID');
        return;
    }

    const requestData = {
        url: videoInput,
        languages: languagesInput || 'en',
        preserve_formatting: preserveFormatting.toString()
    };

    showLoading();
    
    // Generate cURL command
    generateAndDisplayCurl('/api/transcript', 'POST', requestData);
    
    fetch('/api/transcript', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify(requestData)
    })
    .then(response => response.json())
    .then(data => {
        hideLoading();
        displayResponse(data);
    })
    .catch(error => {
        hideLoading();
        showError('Network error: ' + error.message);
    });
}

function handleGetFullTranscript() {
    const videoInput = document.getElementById('videoInput').value.trim();
    const languagesInput = document.getElementById('languagesInput').value.trim();
    const separatorInput = document.getElementById('separatorInput').value;
    const includeTimestamps = document.getElementById('includeTimestamps').checked;
    const escapeSpecialChars = document.getElementById('escapeSpecialChars').checked;

    if (!videoInput) {
        showError('Please enter a YouTube video URL or ID');
        return;
    }

    const requestData = {
        url: videoInput,
        languages: languagesInput || 'en',
        separator: separatorInput || ' ',
        include_timestamps: includeTimestamps.toString(),
        escape_special_chars: escapeSpecialChars.toString()
    };

    showLoading();
    
    // Generate cURL command
    generateAndDisplayCurl('/api/transcript/full', 'POST', requestData);
    
    fetch('/api/transcript/full', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify(requestData)
    })
    .then(response => response.json())
    .then(data => {
        hideLoading();
        displayResponse(data);
    })
    .catch(error => {
        hideLoading();
        showError('Network error: ' + error.message);
    });
}

function handleListTranscripts() {
    const videoInput = document.getElementById('videoInput').value.trim();

    if (!videoInput) {
        showError('Please enter a YouTube video URL or ID');
        return;
    }

    // Extract video ID from URL if needed
    const videoId = extractVideoId(videoInput);
    if (!videoId) {
        showError('Invalid YouTube URL or video ID');
        return;
    }

    showLoading();

    // Generate cURL command
    generateAndDisplayCurl(`/api/transcript/list/${videoId}`, 'GET');

    fetch(`/api/transcript/list/${videoId}`)
    .then(response => response.json())
    .then(data => {
        hideLoading();
        displayResponse(data);
    })
    .catch(error => {
        hideLoading();
        showError('Network error: ' + error.message);
    });
}

function extractVideoId(input) {
    // If it's already a video ID (11 characters, no http)
    if (input.length === 11 && !input.startsWith('http')) {
        return input;
    }

    // Extract from various YouTube URL formats
    const patterns = [
        /(?:youtube\.com\/watch\?v=|youtu\.be\/|youtube\.com\/embed\/)([^&\n?#]+)/,
        /youtube\.com\/watch\?.*v=([^&\n?#]+)/
    ];

    for (const pattern of patterns) {
        const match = input.match(pattern);
        if (match) {
            return match[1];
        }
    }

    return null;
}

function showLoading() {
    const loadingSpinner = document.getElementById('loadingSpinner');
    const responseOutput = document.getElementById('responseOutput');
    
    if (loadingSpinner) {
        loadingSpinner.classList.remove('d-none');
    }
    
    if (responseOutput) {
        responseOutput.textContent = '';
    }
}

function hideLoading() {
    const loadingSpinner = document.getElementById('loadingSpinner');
    
    if (loadingSpinner) {
        loadingSpinner.classList.add('d-none');
    }
}

function displayResponse(data) {
    const responseOutput = document.getElementById('responseOutput');
    
    if (responseOutput) {
        responseOutput.textContent = JSON.stringify(data, null, 2);
        
        // Add syntax highlighting classes if available
        if (data.status === 'success') {
            responseOutput.classList.add('text-success');
            responseOutput.classList.remove('text-danger');
        } else {
            responseOutput.classList.add('text-danger');
            responseOutput.classList.remove('text-success');
        }
    }
}

function generateAndDisplayCurl(endpoint, method, data = null) {
    const baseUrl = window.location.origin;
    let curlCommand = `curl -X ${method} "${baseUrl}${endpoint}"`;
    
    if (method === 'POST' && data) {
        curlCommand += ` \\\n  -H "Content-Type: application/json" \\\n  -d '${JSON.stringify(data)}'`;
    }
    
    const curlOutput = document.getElementById('curlOutput');
    if (curlOutput) {
        curlOutput.textContent = curlCommand;
    }
    
    // Store for copying
    window.currentCurlCommand = curlCommand;
}

function initializeTabSwitching() {
    const responseTab = document.getElementById('responseTab');
    const curlTab = document.getElementById('curlTab');
    const responseContent = document.getElementById('responseContent');
    const curlContent = document.getElementById('curlContent');
    const copyCurlBtn = document.getElementById('copyCurlBtn');
    
    if (responseTab && curlTab && responseContent && curlContent) {
        responseTab.addEventListener('change', function() {
            if (this.checked) {
                responseContent.classList.remove('d-none');
                curlContent.classList.add('d-none');
            }
        });
        
        curlTab.addEventListener('change', function() {
            if (this.checked) {
                responseContent.classList.add('d-none');
                curlContent.classList.remove('d-none');
            }
        });
    }
    
    if (copyCurlBtn) {
        copyCurlBtn.addEventListener('click', function() {
            if (window.currentCurlCommand) {
                copyToClipboard(window.currentCurlCommand);
            }
        });
    }
}

function showError(message) {
    const responseOutput = document.getElementById('responseOutput');
    
    if (responseOutput) {
        const errorResponse = {
            status: 'error',
            error: message,
            timestamp: new Date().toISOString()
        };
        
        responseOutput.textContent = JSON.stringify(errorResponse, null, 2);
        responseOutput.classList.add('text-danger');
        responseOutput.classList.remove('text-success');
    }
}

function addSampleDataButtons() {
    const videoInput = document.getElementById('videoInput');
    
    if (videoInput) {
        // Add sample video buttons (using well-known public videos)
        const sampleContainer = document.createElement('div');
        sampleContainer.className = 'mt-2';
        sampleContainer.innerHTML = `
            <small class="text-muted d-block mb-1">Quick samples:</small>
            <div class="btn-group-sm" role="group">
                <button type="button" class="btn btn-outline-secondary btn-sm sample-btn" 
                        data-video="dQw4w9WgXcQ">Rick Roll</button>
                <button type="button" class="btn btn-outline-secondary btn-sm sample-btn" 
                        data-video="jNQXAC9IVRw">Me at the zoo</button>
                <button type="button" class="btn btn-outline-secondary btn-sm sample-btn" 
                        data-video="9bZkp7q19f0">Gangnam Style</button>
            </div>
        `;
        
        videoInput.parentNode.appendChild(sampleContainer);
        
        // Add click handlers for sample buttons
        const sampleButtons = sampleContainer.querySelectorAll('.sample-btn');
        sampleButtons.forEach(button => {
            button.addEventListener('click', function() {
                const videoId = this.getAttribute('data-video');
                videoInput.value = videoId;
                
                // Remove active class from all buttons
                sampleButtons.forEach(btn => btn.classList.remove('active'));
                // Add active class to clicked button
                this.classList.add('active');
            });
        });
    }
}

// Utility functions
function copyToClipboard(text) {
    if (navigator.clipboard) {
        navigator.clipboard.writeText(text).then(() => {
            showToast('Copied to clipboard!');
        }).catch(err => {
            console.error('Failed to copy: ', err);
        });
    } else {
        // Fallback for older browsers
        const textArea = document.createElement('textarea');
        textArea.value = text;
        document.body.appendChild(textArea);
        textArea.select();
        try {
            document.execCommand('copy');
            showToast('Copied to clipboard!');
        } catch (err) {
            console.error('Failed to copy: ', err);
        }
        document.body.removeChild(textArea);
    }
}

function showToast(message) {
    // Simple toast notification
    const toast = document.createElement('div');
    toast.className = 'position-fixed top-0 end-0 m-3 alert alert-success alert-dismissible';
    toast.style.zIndex = '9999';
    toast.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    document.body.appendChild(toast);
    
    // Auto remove after 3 seconds
    setTimeout(() => {
        if (toast.parentNode) {
            toast.parentNode.removeChild(toast);
        }
    }, 3000);
}

// Format timestamp to human readable
function formatTimestamp(seconds) {
    const minutes = Math.floor(seconds / 60);
    const remainingSeconds = Math.floor(seconds % 60);
    return `${minutes}:${remainingSeconds.toString().padStart(2, '0')}`;
}

// Validate YouTube URL
function isValidYouTubeUrl(url) {
    const patterns = [
        /^https?:\/\/(www\.)?(youtube\.com|youtu\.be)\/.+/,
        /^[a-zA-Z0-9_-]{11}$/ // Direct video ID
    ];
    
    return patterns.some(pattern => pattern.test(url));
}

// Add copy buttons to code blocks
function addCopyButtons() {
    const codeBlocks = document.querySelectorAll('pre');
    
    codeBlocks.forEach(block => {
        if (block.querySelector('.code-copy-btn')) return; // Already has copy button
        
        const copyBtn = document.createElement('button');
        copyBtn.className = 'code-copy-btn';
        copyBtn.innerHTML = '<i data-feather="copy"></i>';
        copyBtn.addEventListener('click', () => {
            copyToClipboard(block.textContent);
        });
        
        block.style.position = 'relative';
        block.appendChild(copyBtn);
        
        // Re-initialize feather icons
        if (window.feather) {
            window.feather.replace();
        }
    });
}

// Initialize copy buttons when page loads
document.addEventListener('DOMContentLoaded', addCopyButtons);

// Smooth scrolling for navigation links
document.addEventListener('DOMContentLoaded', function() {
    const navLinks = document.querySelectorAll('a[href^="#"]');
    
    navLinks.forEach(link => {
        link.addEventListener('click', function(e) {
            e.preventDefault();
            
            const targetId = this.getAttribute('href');
            const targetElement = document.querySelector(targetId);
            
            if (targetElement) {
                targetElement.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });
});

// Form validation
function validateForm() {
    const videoInput = document.getElementById('videoInput');
    const languagesInput = document.getElementById('languagesInput');
    
    let isValid = true;
    
    // Validate video input
    if (!videoInput.value.trim()) {
        videoInput.classList.add('is-invalid');
        isValid = false;
    } else if (!isValidYouTubeUrl(videoInput.value.trim())) {
        videoInput.classList.add('is-invalid');
        isValid = false;
    } else {
        videoInput.classList.remove('is-invalid');
        videoInput.classList.add('is-valid');
    }
    
    // Validate languages input
    const languages = languagesInput.value.trim();
    if (languages && !/^[a-z]{2}(,[a-z]{2})*$/i.test(languages)) {
        languagesInput.classList.add('is-invalid');
        isValid = false;
    } else {
        languagesInput.classList.remove('is-invalid');
        if (languages) {
            languagesInput.classList.add('is-valid');
        }
    }
    
    return isValid;
}

// Real-time validation
document.addEventListener('DOMContentLoaded', function() {
    const videoInput = document.getElementById('videoInput');
    const languagesInput = document.getElementById('languagesInput');
    
    if (videoInput) {
        videoInput.addEventListener('input', validateForm);
    }
    
    if (languagesInput) {
        languagesInput.addEventListener('input', validateForm);
    }
});
