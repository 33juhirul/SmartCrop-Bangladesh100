
import tensorflow as tf
from tensorflow.keras import layers, models
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from pathlib import Path
import json

# 1. Dataset path
DATASET_DIR = Path("data/leaf_images/extracted/RiceLeafBD")

# 2. Image configuration
IMAGE_SIZE = (128, 128)
BATCH_SIZE = 32
EPOCHS = 15
SEED = 42

# 3. Check dataset
if not DATASET_DIR.exists():
    raise FileNotFoundError(f"Dataset not found: {DATASET_DIR}")

# 4. Load and split dataset
datagen = ImageDataGenerator(
    rescale=1.0 / 255,
    validation_split=0.20,
    rotation_range=20,
    zoom_range=0.15,
    horizontal_flip=True
)

train_data = datagen.flow_from_directory(
    DATASET_DIR,
    target_size=IMAGE_SIZE,
    batch_size=BATCH_SIZE,
    class_mode="categorical",
    subset="training",
    seed=SEED
)

validation_data = datagen.flow_from_directory(
    DATASET_DIR,
    target_size=IMAGE_SIZE,
    batch_size=BATCH_SIZE,
    class_mode="categorical",
    subset="validation",
    seed=SEED,
    shuffle=False
)

# 5. Build CNN model
model = models.Sequential([
    layers.Input(shape=(128, 128, 3)),

    layers.Conv2D(32, (3, 3), activation="relu"),
    layers.MaxPooling2D((2, 2)),

    layers.Conv2D(64, (3, 3), activation="relu"),
    layers.MaxPooling2D((2, 2)),

    layers.Conv2D(128, (3, 3), activation="relu"),
    layers.MaxPooling2D((2, 2)),

    layers.Flatten(),
    layers.Dense(128, activation="relu"),
    layers.Dropout(0.5),

    layers.Dense(train_data.num_classes, activation="softmax")
])

# 6. Compile model
model.compile(
    optimizer="adam",
    loss="categorical_crossentropy",
    metrics=["accuracy"]
)

model.summary()

# 7. Train model
history = model.fit(
    train_data,
    validation_data=validation_data,
    epochs=EPOCHS
)

# 8. Save trained model
Path("models").mkdir(exist_ok=True)

model.save("models/leaf_disease_cnn.keras")

# 9. Save class names
class_names = {
    int(index): name
    for name, index in train_data.class_indices.items()
}

with open("models/leaf_class_names.json", "w") as file:
    json.dump(class_names, file, indent=4)

# 10. Evaluate model
loss, accuracy = model.evaluate(validation_data)

print("\nTraining completed!")
print(f"Validation Accuracy: {accuracy * 100:.2f}%")
print("Model saved: models/leaf_disease_cnn.keras")
print("Class names saved: models/leaf_class_names.json")
