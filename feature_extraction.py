import numpy as np
import librosa
from sklearn.preprocessing import StandardScaler


# Function to extract features from audio files using librosa
def extract_features(file_path, mfcc=True, chroma=True, mel=True, pitch=True):
    try:
        y, sr = librosa.load(file_path, mono=True, sr=None)  # Load audio
        features = []

        # Extract MFCC features
        if mfcc:
            mfccs = np.mean(librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13), axis=1)
            features.extend(mfccs)

        # Extract Chroma features
        if chroma:
            chroma = np.mean(librosa.feature.chroma_stft(y=y, sr=sr), axis=1)
            features.extend(chroma)

        # Extract Mel Spectrogram features
        if mel:
            mel = np.mean(librosa.feature.melspectrogram(y=y, sr=sr), axis=1)
            features.extend(mel)

        # Extract Pitch (optional)
        if pitch:
            try:
                # Extract pitch using librosa.pyin
                pitches, voiced_flags = librosa.pyin(y, 
                                                     fmin=librosa.note_to_hz('C2'), 
                                                     fmax=librosa.note_to_hz('C7'))
                # Filter out NaN values
                valid_pitches = pitches[~np.isnan(pitches)]
                avg_pitch = np.mean(valid_pitches) if len(valid_pitches) > 0 else 0
                features.append(avg_pitch)  # Append the average pitch
            except Exception as e:
                print(f"Pitch extraction failed: {e}")
                features.append(0)  # Append 0 if pitch extraction fails

        # Normalize features
        features = np.array(features)
        features = StandardScaler().fit_transform(features.reshape(-1, 1)).flatten()
        return features

    except Exception as e:
        print(f"Error processing {file_path}: {e}")
        return None
