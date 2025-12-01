// Get DOM elements
const dropArea = document.getElementById('drop-area');
const browseBtn = document.getElementById('browse-btn');
const fileInput = document.getElementById('audio-file');
const fileInfo = document.getElementById('file-info');
const uploadBtn = document.getElementById('upload-btn');
const resultContainer = document.getElementById('result-container');
const resultText = document.getElementById('result');
const probabilityFill = document.getElementById('probability-fill');
const probabilityText = document.getElementById('probability-text');
const statusText = document.getElementById('status-text');
const indicatorLight = document.getElementById('indicator-light');

// Event listeners for drag and drop
['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
    dropArea.addEventListener(eventName, preventDefaults, false);
});

function preventDefaults(e) {
    e.preventDefault();
    e.stopPropagation();
}

// Highlight drop area when item is dragged over it
['dragenter', 'dragover'].forEach(eventName => {
    dropArea.addEventListener(eventName, highlight, false);
});

['dragleave', 'drop'].forEach(eventName => {
    dropArea.addEventListener(eventName, unhighlight, false);
});

function highlight() {
    dropArea.style.borderColor = '#ff4757';
    dropArea.style.backgroundColor = 'rgba(255, 71, 87, 0.1)';
    dropArea.style.transform = 'scale(1.02)';
}

function unhighlight() {
    dropArea.style.borderColor = '#dfe4ea';
    dropArea.style.backgroundColor = '';
    dropArea.style.transform = 'scale(1)';
}

// Handle dropped files
dropArea.addEventListener('drop', handleDrop, false);

function handleDrop(e) {
    const dt = e.dataTransfer;
    const files = dt.files;
    handleFiles(files);
}

// Handle file selection via browse button
browseBtn.addEventListener('click', () => {
    fileInput.click();
});

fileInput.addEventListener('change', () => {
    handleFiles(fileInput.files);
});

// Process selected files
function handleFiles(files) {
    if (files.length > 0) {
        const file = files[0];
        if (file.type.startsWith('audio/')) {
            displayFileInfo(file);
            uploadBtn.disabled = false;
        } else {
            alert('Please select an audio file (.wav, .mp3, .ogg, .flac)');
            resetFileInput();
        }
    }
}

// Display file information
function displayFileInfo(file) {
    const fileSize = formatFileSize(file.size);
    fileInfo.innerHTML = `
        <strong>${file.name}</strong> (${fileSize})
        <br>Type: ${file.type || 'Unknown'}
    `;
}

// Format file size
function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
}

// Reset file input
function resetFileInput() {
    fileInput.value = '';
    fileInfo.innerHTML = '';
    uploadBtn.disabled = true;
}

// Handle upload button click
uploadBtn.addEventListener('click', function(e) {
    e.preventDefault();
    
    if (!fileInput.files[0]) {
        alert('Please select a file first');
        return;
    }

    // Update status
    statusText.textContent = 'Processing audio...';
    indicatorLight.className = 'indicator-light processing';
    
    const formData = new FormData();
    formData.append('file', fileInput.files[0]);

    fetch('/detect', {
        method: 'POST',
        body: formData
    })
    .then(response => response.json())
    .then(data => {
        displayResults(data);
        statusText.textContent = 'Detection complete';
        indicatorLight.className = 'indicator-light';
    })
    .catch(error => {
        console.error('Error uploading file:', error);
        resultText.textContent = `Error uploading file: ${error.message}`;
        resultText.className = 'result-text no-scream';
        statusText.textContent = 'Error occurred';
        indicatorLight.className = 'indicator-light error';
    });
});

// Display detection results
function displayResults(data) {
    resultContainer.style.display = 'block';
    
    if (data.result) {
        resultText.textContent = data.result;
        resultText.className = data.result.includes('Scream detected') ? 
            'result-text scream-detected' : 'result-text no-scream';
            
        if (data.scream_prob) {
            const prob = parseFloat(data.scream_prob);
            probabilityFill.style.width = `${prob * 100}%`;
            probabilityText.textContent = `${(prob * 100).toFixed(2)}%`;
        }
    } else if (data.error) {
        resultText.textContent = `Error: ${data.error}`;
        resultText.className = 'result-text no-scream';
    }
}

// Initialize
resetFileInput();
resultContainer.style.display = 'none';