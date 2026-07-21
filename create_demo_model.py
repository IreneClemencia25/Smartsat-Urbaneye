from sklearn.svm import SVC
from sklearn.preprocessing import LabelEncoder
import joblib
import numpy as np

# Dummy training data
X_dummy = np.random.rand(10, 1280)  # feature size of MobileNetV2 avg pooling
y_dummy = np.random.choice(["residential", "industrial", "highway"], size=10)

# Encode labels
encoder = LabelEncoder()
y_encoded = encoder.fit_transform(y_dummy)

# Train SVM
svm = SVC(kernel="linear", probability=True)
svm.fit(X_dummy, y_encoded)

# Save model
joblib.dump((svm, encoder), "svm_model.pkl")
