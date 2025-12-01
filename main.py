import numpy as np
import librosa
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
from tensorflow.keras import layers, models
from tensorflow.keras.models import load_model
from tensorflow.keras.utils import to_categorical
import sounddevice as sd
from scipy.io.wavfile import write
import os
import joblib

# Function to extract features from audio files
def extract_features(file_path, mfcc=True, chroma=True, mel=True, pitch=False):
    try:
        print(f"Processing file: {file_path}")
        y, sr = librosa.load(file_path, mono=True, sr=None)
        features = []

        if mfcc:
            mfccs = np.mean(librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13), axis=1)
            features.extend(mfccs)

        if chroma:
            chroma = np.mean(librosa.feature.chroma_stft(y=y, sr=sr), axis=1)
            features.extend(chroma)

        if mel:
            mel = np.mean(librosa.feature.melspectrogram(y=y, sr=sr), axis=1)
            features.extend(mel)

        if pitch:
            try:
                pyin_output = librosa.pyin(y, fmin=librosa.note_to_hz('C2'), fmax=librosa.note_to_hz('C7'))
                pitches = pyin_output[0]
                valid_pitches = pitches[~np.isnan(pitches)]
                avg_pitch = np.mean(valid_pitches) if len(valid_pitches) > 0 else 0
                features.append(avg_pitch)
            except Exception as e:
                print(f"Pitch extraction error: {e}")
                features.append(0)

        if len(features) == 0:
            return None

        features = np.array(features)
        return features

    except Exception as e:
        print(f"Error processing {file_path}: {e}")
        return None

# Function to train the Random Forest model
def train_rf_model(X_train, y_train):
    model_rf = RandomForestClassifier(n_estimators=100, random_state=42)
    model_rf.fit(X_train, y_train)
    return model_rf

# Function to train the Neural Network model
def train_nn_model(X_train, y_train, X_test, y_test):
    X_train = X_train.reshape(X_train.shape[0], X_train.shape[1], 1)
    X_test = X_test.reshape(X_test.shape[0], X_test.shape[1], 1)

    model_nn = models.Sequential([
        layers.Conv1D(64, 3, activation='relu', input_shape=(X_train.shape[1], 1)),
        layers.MaxPooling1D(2),
        layers.Conv1D(128, 3, activation='relu'),
        layers.MaxPooling1D(2),
        layers.Flatten(),
        layers.Dense(128, activation='relu'),
        layers.Dense(2, activation='softmax')
    ])
    model_nn.compile(optimizer='adam', loss='sparse_categorical_crossentropy', metrics=['accuracy'])
    model_nn.fit(X_train, y_train, epochs=10, validation_data=(X_test, y_test), batch_size=32)
    return model_nn

# Function to predict scream from audio
def predict_audio(file_path, model_rf, model_nn, scaler):
    print(f"Predicting audio: {file_path}")
    feature = extract_features(file_path)
    if feature is None:
        print("Failed to extract features.")
        return None

    feature = scaler.transform(feature.reshape(1, -1))

    # Neural Network prediction
    feature_nn = feature.reshape(1, feature.shape[1], 1)
    scream_prob_nn = model_nn.predict(feature_nn)[0][1]
    print(f"Neural Network scream probability: {scream_prob_nn}")

    # Random Forest prediction
    scream_prob_rf = model_rf.predict_proba(feature)[0][1]
    print(f"Random Forest scream probability: {scream_prob_rf}")

    # Threshold-based decision
    if scream_prob_nn > 0.5 or scream_prob_rf > 0.5:
        return 1
    else:
        return 0

# Function to record audio
def record_audio(output_file, duration=10, sample_rate=44100):
    print(f"Recording... Please speak for {duration} seconds.")
    audio_data = sd.rec(int(duration * sample_rate), samplerate=sample_rate, channels=1, dtype=np.int16)
    sd.wait()
    write(output_file, sample_rate, audio_data)
    print(f"Recording saved to {output_file}.")

# Main script
if __name__ == "__main__":
    scream_folder = "Assets/positive"
    non_scream_folder = "Assets/negative"
    model_file_rf = 'rf_model.pkl'
    model_file_nn = 'nn_model.h5'
    scaler_file = 'scaler.pkl'

    features, labels = [], []

    # Load and preprocess data
    for folder, label in [(scream_folder, 1), (non_scream_folder, 0)]:
        for filename in os.listdir(folder):
            if filename.endswith(".wav"):
                file_path = os.path.join(folder, filename)
                feature = extract_features(file_path)
                if feature is not None:
                    features.append(feature)
                    labels.append(label)

    features = np.array(features)
    labels = np.array(labels)

    scaler = StandardScaler()
    features = scaler.fit_transform(features)
    joblib.dump(scaler, scaler_file)

    X_train, X_test, y_train, y_test = train_test_split(features, labels, test_size=0.2, random_state=42)

    # Train or load models
    if os.path.exists(model_file_rf) and os.path.exists(model_file_nn):
        model_rf = joblib.load(model_file_rf)
        model_nn = load_model(model_file_nn)
        print("Models loaded from disk.")
    else:
        model_rf = train_rf_model(X_train, y_train)
        joblib.dump(model_rf, model_file_rf)

        model_nn = train_nn_model(X_train, y_train, X_test, y_test)
        model_nn.save(model_file_nn)
        print("Models trained and saved to disk.")

    # Test with recorded audio
    output_file = "recorded_test.wav"
    record_audio(output_file, duration=10)

    if os.path.exists(output_file):
        prediction = predict_audio(output_file, model_rf, model_nn, scaler)
        if prediction == 1:
            print("Scream detected! Alerting nearby officer.")
        else:
            print("No scream detected. No alert required.")
    else:
        print("Recording failed. File not found.")
