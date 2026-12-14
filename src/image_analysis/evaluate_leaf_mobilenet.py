
import tensorflow as tf
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

from pathlib import Path
from sklearn.metrics import confusion_matrix, classification_report
from tensorflow.keras.preprocessing.image import ImageDataGenerator

# 1. Paths
DATASET_DIR = Path("data/leaf_images/extracted/RiceLeafBD")
MODEL_PATH = "models/leaf_mobilenet_best.keras"

# 2. Load best MobileNetV2 model
model = tf.keras.models.load_model(MODEL_PATH)

# 3. Load validation data
datagen = ImageDataGenerator(
    preprocessing_function=tf.keras.applications.mobilenet_v2.preprocess_input,
    validation_split=0.20
)

validation_data = datagen.flow_from_directory(
    DATASET_DIR,
    target_size=(160, 160),
    batch_size=32,
    class_mode="categorical",
    subset="validation",
    seed=42,
    shuffle=False
)

# 4. Get class names
class_names = list(validation_data.class_indices.keys())

print("Classes:", class_names)

# 5. Predict
predictions = model.predict(validation_data)

y_pred = np.argmax(predictions, axis=1)
y_true = validation_data.classes

# 6. Classification report
print("\nMobileNetV2 Classification Report:\n")

print(classification_report(
    y_true,
    y_pred,
    target_names=class_names,
    digits=4
))

# 7. Confusion matrix
cm = confusion_matrix(y_true, y_pred)

print("\nConfusion Matrix:\n")
print(cm)

# 8. Plot confusion matrix
plt.figure(figsize=(9, 7))

sns.heatmap(
    cm,
    annot=True,
    fmt="d",
    cmap="Greens",
    xticklabels=class_names,
    yticklabels=class_names
)

plt.title("MobileNetV2 Rice Leaf Disease Confusion Matrix")
plt.xlabel("Predicted Label")
plt.ylabel("Actual Label")
plt.xticks(rotation=30)
plt.yticks(rotation=0)
plt.tight_layout()

# 9. Save output
Path("outputs").mkdir(exist_ok=True)

plt.savefig(
    "outputs/leaf_mobilenet_confusion_matrix.png",
    dpi=300
)

plt.show()

print("\nMobileNetV2 evaluation completed!")
