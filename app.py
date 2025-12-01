from flask import Flask, render_template, request, jsonify
from werkzeug.utils import secure_filename
import os
import numpy as np
import librosa
from tensorflow.keras.models import load_model
from pydub import AudioSegment
import logging

# Set FFmpeg paths (ensure these are correct for your system)
AudioSegment.converter = r"C:/ffmpeg-7.1-full_build/bin/ffmpeg.exe"
AudioSegment.ffprobe = r"C:/ffmpeg-7.1-full_build/bin/ffprobe.exe"

# Initialize Flask app
app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads/'
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Configure logging
logging.basicConfig(level=logging.DEBUG)

# Load the pre-trained scream detection model
model = load_model('scream_detection_model.h5')

def convert_to_wav(file_path):
    """Converts audio file to .wav format using pydub."""
    try:
        logging.info(f"Converting {file_path} to .wav format")
        audio = AudioSegment.from_file(file_path)
        wav_file_path = file_path.rsplit('.', 1)[0] + '.wav'
        audio.export(wav_file_path, format='wav')
        logging.info(f"Conversion successful, saved to {wav_file_path}")
        return wav_file_path
    except Exception as e:
        logging.error(f"Error converting audio: {e}")
        return None

def extract_features(file_path):
    """Extracts features like MFCC, delta, and delta-delta from an audio file."""
    try:
        logging.info(f"Extracting features from {file_path}")
        y, sr = librosa.load(file_path, sr=None)
        mfcc = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=39)  # 39 MFCC coefficients
        delta_mfcc = librosa.feature.delta(mfcc)
        delta2_mfcc = librosa.feature.delta(mfcc, order=2)
        features = np.hstack([np.mean(mfcc, axis=1), 
                              np.mean(delta_mfcc, axis=1), 
                              np.mean(delta2_mfcc, axis=1)])
        logging.info("Feature extraction successful")
        return features
    except Exception as e:
        logging.error(f"Error processing audio features: {e}")
        return None

def predict_audio(file_path):
    """Predicts whether the audio contains a scream using the model."""
    try:
        features = extract_features(file_path)
        if features is None:
            return None

        # Reshape features to match model input shape
        features = features.reshape(1, -1)  # Ensure it's a 2D array for model input
        prediction = model.predict(features)
        scream_prob = prediction[0][1]  # Assuming the 2nd class represents screams
        logging.info(f"Scream probability: {scream_prob}")
        return scream_prob
    except Exception as e:
        logging.error(f"Error predicting audio: {e}")
        return None

@app.route('/')
def index():
    """Renders the index page."""
    return render_template('index.html')

@app.route('/detect', methods=['POST'])
def detect():
    """Handles file uploads and performs scream detection."""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file uploaded'}), 400

        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400

        # Save the uploaded file
        filename = secure_filename(file.filename)
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(file_path)

        # Convert to .wav if needed
        if not file_path.endswith('.wav'):
            file_path = convert_to_wav(file_path)
            if file_path is None:
                return jsonify({'error': 'Failed to convert file to .wav format'}), 500

        # Predict scream probability
        scream_prob = predict_audio(file_path)
        if scream_prob is None:
            return jsonify({'error': 'Failed to process audio'}), 500

        # Determine the result based on scream probability
        result = 'Scream Detected!' if scream_prob > 0.5 else 'No Scream Detected.'
        return jsonify({'result': result, 'scream_prob': scream_prob})
    
    except Exception as e:
        logging.error(f"Error in /detect route: {e}")
        return jsonify({'error': 'Internal Server Error'}), 500

if __name__ == '__main__':
    app.run(debug=True)
