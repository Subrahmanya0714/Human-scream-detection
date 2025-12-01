// Variables to store audio recording state
let mediaRecorder;
let audioChunks = [];
let recordingStartTime;
let timerInterval;

// Get DOM elements
const startRecordingBtn = document.getElementById('start-recording');
const stopRecordingBtn = document.getElementById('stop-recording');
const submitRecordedBtn = document.getElementById('submit-recorded');
const audioPlayback = document.getElementById('audio-playback');
const timerDisplay = document.getElementById('timer');
const resultContainer = document.getElementById('result-container');
const resultText = document.getElementById('result');
const probabilityFill = document.getElementById('probability-fill');
const probabilityText = document.getElementById('probability-text');
const statusText = document.getElementById('status-text');
const indicatorLight = document.getElementById('indicator-light');

// Handle start recording
startRecordingBtn.addEventListener('click', function() {
    audioChunks = [];
    
    navigator.mediaDevices.getUserMedia({ audio: true })
    .then(stream => {
        mediaRecorder = new MediaRecorder(stream);
        
        mediaRecorder.ondataavailable = event => {
            audioChunks.push(event.data);
        };

        mediaRecorder.onstop = () => {
            const audioBlob = new Blob(audioChunks, { type: 'audio/wav' });
            const audioUrl = URL.createObjectURL(audioBlob);
            audioPlayback.src = audioUrl;
            
            // Enable submit button
            submitRecordedBtn.style.display = 'inline';
            
            // Stop timer
            clearInterval(timerInterval);
            
            // Update timer styling
            timerDisplay.classList.remove('timer-recording');
        };

        mediaRecorder.start();
        
        // Update UI for recording state
        startRecordingBtn.style.display = 'none';
        stopRecordingBtn.style.display = 'inline';
        
        // Start timer
        startTimer();
        
        // Update status
        statusText.textContent = 'Recording...';
        indicatorLight.className = 'indicator-light processing';
        timerDisplay.classList.add('timer-recording');
    })
    .catch(err => {
        console.error('Error accessing microphone:', err);
        statusText.textContent = 'Microphone access denied';
        indicatorLight.className = 'indicator-light error';
        alert('Could not access microphone. Please ensure you have granted permission.');
    });
});

// Handle stop recording
stopRecordingBtn.addEventListener('click', function() {
    if (mediaRecorder && mediaRecorder.state !== 'inactive') {
        mediaRecorder.stop();
        
        // Update UI
        stopRecordingBtn.style.display = 'none';
        startRecordingBtn.style.display = 'inline';
        
        // Update status
        statusText.textContent = 'Recording stopped';
        indicatorLight.className = 'indicator-light';
    }
});

// Handle submit recorded audio
submitRecordedBtn.addEventListener('click', function() {
    // Update status
    statusText.textContent = 'Processing recording...';
    indicatorLight.className = 'indicator-light processing';
    
    const audioBlob = new Blob(audioChunks, { type: 'audio/wav' });
    
    // Upload the recorded audio
    const formData = new FormData();
    formData.append('file', audioBlob, 'recorded_audio.wav');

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

// Timer functions
function startTimer() {
    recordingStartTime = new Date();
    timerInterval = setInterval(updateTimer, 1000);
}

function updateTimer() {
    const currentTime = new Date();
    const elapsedTime = new Date(currentTime - recordingStartTime);
    const minutes = elapsedTime.getMinutes().toString().padStart(2, '0');
    const seconds = elapsedTime.getSeconds().toString().padStart(2, '0');
    timerDisplay.textContent = `${minutes}:${seconds}`;
}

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
resultContainer.style.display = 'none';