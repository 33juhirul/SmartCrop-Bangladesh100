
import tensorflow as tf
import numpy as np
import json
import matplotlib.pyplot as plt
import seaborn as sns

from pathlib import Path
from sklearn.metrics import (
    confusion_matrix,
    classification_report
)
from tensorflow.keras.preprocessing.image import ImageDataGenerator

# 1. Paths
DATASET_DIR = Path("data/leaf_images/extracted/RiceLeafBD")
MODEL_PATH = "models/leaf_disease_cnn.keras"
CLASS_PATH = "models/leaf_class_names.json"

# 2. Load trained CNN
model = tf.keras.models.load_model(MODEL_PATH)

# 3. Load class names
with open(CLASS_PATH, "r") as file:
    class_mapping = json.load(file)

class_names = [
    class_mapping[str(i)]
    for i in range(len(class_mapping))
]

print("Classes:", class_names)

# 4. Load validation data without augmentation
datagen = ImageDataGenerator(
    rescale=1.0 / 255,
    validation_split=0.20
)

validation_data = datagen.flow_from_directory(
    DATASET_DIR,
    target_size=(128, 128),
    batch_size=32,
    class_mode="categorical",
    subset="validation",
    seed=42,
    shuffle=False
)

# 5. Predict
predictions = model.predict(validation_data)

y_pred = np.argmax(predictions, axis=1)
y_true = validation_data.classes

# 6. Classification Report
print("\nClassification Report:\n")

print(classification_report(
    y_true,
    y_pred,
    target_names=class_names
))

# 7. Confusion Matrix
cm = confusion_matrix(y_true, y_pred)

plt.figure(figsize=(9, 7))

sns.heatmap(
    cm,
    annot=True,
    fmt="d",
    cmap="Blues",
    xticklabels=class_names,
    yticklabels=class_names
)

plt.title("Rice Leaf Disease CNN - Confusion Matrix")
plt.xlabel("Predicted Label")
plt.ylabel("Actual Label")
plt.xticks(rotation=30)
plt.yticks(rotation=0)
plt.tight_layout()

# 8. Save plot
Path("outputs").mkdir(exist_ok=True)

plt.savefig(
    "outputs/leaf_cnn_confusion_matrix.png",
    dpi=300
)

plt.show()

print("\nConfusion matrix saved successfully!")
