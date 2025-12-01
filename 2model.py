import os
import numpy as np
import librosa
from sklearn.model_selection import train_test_split
from tensorflow.keras import layers, models
from sklearn.preprocessing import LabelEncoder
from tensorflow.keras.utils import to_categorical
from tensorflow.keras.callbacks import EarlyStopping

# Define the function to extract features from audio files
def extract_features(file_path, mfcc=True, chroma=True, mel=True):
    y, sr = librosa.load(file_path, mono=True)
    features = []
    
    if mfcc:
        mfccs = np.mean(librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13), axis=1)
        features.extend(mfccs)
    if chroma:
        chroma_feature = np.mean(librosa.feature.chroma_stft(y=y, sr=sr), axis=1)
        features.extend(chroma_feature)
    if mel:
        mel_feature = np.mean(librosa.feature.melspectrogram(y=y, sr=sr), axis=1)
        features.extend(mel_feature)
    
    return np.array(features)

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
    
    X = np.array(features)
    y = np.array(labels)

    # Encode labels using LabelEncoder
    le = LabelEncoder()
    y = le.fit_transform(y)

    # Convert to one-hot encoding
    y = to_categorical(y)

    # Split the data into training and testing sets
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # Save label encoder classes for use later in the Flask app
    np.save('label_encoder_classes.npy', le.classes_)

    return X_train, X_test, y_train, y_test

# Create the model
def create_model(input_shape):
    model = models.Sequential()
    model.add(layers.Dense(256, activation='relu', input_shape=(input_shape,)))
    model.add(layers.Dropout(0.5))
    model.add(layers.Dense(128, activation='relu'))
    model.add(layers.Dropout(0.5))
    model.add(layers.Dense(64, activation='relu'))
    model.add(layers.Dropout(0.5))
    model.add(layers.Dense(2, activation='softmax'))  # 2 classes (scream or non-scream)

    model.compile(optimizer='adam', loss='categorical_crossentropy', metrics=['accuracy'])
    
    return model

# Train the model
def train_model(X_train, y_train, X_test, y_test):
    input_shape = X_train.shape[1]  # The number of features
    model = create_model(input_shape)

    # Add early stopping to prevent overfitting
    early_stopping = EarlyStopping(monitor='val_loss', patience=5, restore_best_weights=True)

    # Train the model
    history = model.fit(X_train, y_train, epochs=100, batch_size=32,
                        validation_data=(X_test, y_test), callbacks=[early_stopping])

    # Plot accuracy and loss graphs
    import matplotlib.pyplot as plt
    plt.plot(history.history['accuracy'], label='Train accuracy')
    plt.plot(history.history['val_accuracy'], label='Test accuracy')
    plt.title('Model Accuracy')
    plt.legend()
    plt.show()

    plt.plot(history.history['loss'], label='Train loss')
    plt.plot(history.history['val_loss'], label='Test loss')
    plt.title('Model Loss')
    plt.legend()
    plt.show()

    return model

# Main function to load data, train the model, and save it
def main():
    scream_folder = 'Assets/positive'
    non_scream_folder = 'Assets/negative'

    X_train, X_test, y_train, y_test = load_and_preprocess_data(scream_folder, non_scream_folder)

    model = train_model(X_train, y_train, X_test, y_test)

    # Save the trained model to a file
    model.save('scream_detection_model.h5')
    print("Model saved as 'scream_detection_model.h5'")

if __name__ == '__main__':
    main()
