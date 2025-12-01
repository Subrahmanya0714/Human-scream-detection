import numpy as np
import librosa
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from tensorflow.keras import layers, models
from tensorflow.keras.utils import to_categorical
import os
import joblib

# Function to extract features from audio files
def extract_features(file_path):
    try:
        print(f"Extracting features from: {file_path}")
        y, sr = librosa.load(file_path, mono=True, sr=None)

        # Extract MFCCs
        mfccs = np.mean(librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13), axis=1)

        # Extract Chroma feature
        chroma = np.mean(librosa.feature.chroma_stft(y=y, sr=sr), axis=1)

        # Extract Mel spectrogram feature
        mel = np.mean(librosa.feature.melspectrogram(y=y, sr=sr), axis=1)

        # Concatenate all features
        features = np.hstack((mfccs, chroma, mel))
        print(f"Extracted features length: {len(features)}")  # Should be 39 features (13 + 13 + 13)
        return features
    except Exception as e:
        print(f"Error extracting features: {e}")
        return []

# Load and preprocess the dataset
def load_and_preprocess_data(scream_folder, non_scream_folder):
    features = []
    labels = []

    # Load scream data
    for filename in os.listdir(scream_folder):
        path = os.path.join(scream_folder, filename)
        feature = extract_features(path)
        features.append(feature)
        labels.append(1)  # 1 for scream

    # Load non-scream data
    for filename in os.listdir(non_scream_folder):
        path = os.path.join(non_scream_folder, filename)
        feature = extract_features(path)
        features.append(feature)
        labels.append(0)  # 0 for non-scream

    # Convert lists to numpy arrays
    X = np.array(features)
    y = np.array(labels)

    # Encode labels using LabelEncoder
    le = LabelEncoder()
    y = le.fit_transform(y)

    # Convert labels to one-hot encoding
    y = to_categorical(y)

    # Split data into training and testing sets
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    return X_train, X_test, y_train, y_test, le

# Define the model
def create_model(input_shape):
    model = models.Sequential()
    model.add(layers.Dense(256, activation='relu', input_shape=(input_shape,)))
    model.add(layers.Dropout(0.5))
    model.add(layers.Dense(128, activation='relu'))
    model.add(layers.Dropout(0.5))
    model.add(layers.Dense(64, activation='relu'))
    model.add(layers.Dropout(0.5))
    model.add(layers.Dense(2, activation='softmax'))  # 2 output neurons for binary classification

    model.compile(optimizer='adam', loss='categorical_crossentropy', metrics=['accuracy'])
    return model

# Training the model
def train_model(X_train, y_train, X_test, y_test):
    input_shape = X_train.shape[1]
    model = create_model(input_shape)

    # Train the model
    history = model.fit(X_train, y_train, epochs=150, batch_size=32, validation_data=(X_test, y_test))

    # Save the model
    model.save('scream_detection_model.h5')

    # Save the label encoder
    joblib.dump(label_encoder, 'label_encoder.pkl')

    print("Model and Label Encoder saved.")
    return model, history

# Main code to train the model
scream_folder = "Assets/positive"
non_scream_folder = "Assets/negative"

X_train, X_test, y_train, y_test, label_encoder = load_and_preprocess_data(scream_folder, non_scream_folder)
model, history = train_model(X_train, y_train, X_test, y_test)
