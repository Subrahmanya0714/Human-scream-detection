import numpy as np
from sklearn.preprocessing import LabelEncoder
import joblib

# Load the classes from the .npy file
classes = np.load('label_encoder_classes.npy')

# Create a LabelEncoder instance
label_encoder = LabelEncoder()

# Fit the encoder with the loaded classes (you may need to reshape if it's 2D)
label_encoder.classes_ = classes

# Save the encoder to a file (so you can use it later)
joblib.dump(label_encoder, 'label_encoder.pkl')

print("Label encoder saved successfully!")
