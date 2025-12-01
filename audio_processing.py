import librosa

file_path = "Assets/testing/n1.wav"

try:
    y, sr = librosa.load(file_path, mono=True)
    pitches, voiced_flags = librosa.pyin(y, 
                                         fmin=librosa.note_to_hz('C2'), 
                                         fmax=librosa.note_to_hz('C7'))
    print(f"Pitches: {pitches}")
    print(f"Voiced Flags: {voiced_flags}")
except Exception as e:
    print(f"Error: {e}")
