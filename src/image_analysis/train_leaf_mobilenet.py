
import tensorflow as tf
from tensorflow.keras import layers, models
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from pathlib import Path
import json

# 1. Configuration
DATASET_DIR = Path("data/leaf_images/extracted/RiceLeafBD")
IMAGE_SIZE = (160, 160)
BATCH_SIZE = 32
EPOCHS = 15
SEED = 42

# 2. Dataset augmentation
train_datagen = ImageDataGenerator(
    preprocessing_function=tf.keras.applications.mobilenet_v2.preprocess_input,
    validation_split=0.20,
    rotation_range=25,
    width_shift_range=0.15,
    height_shift_range=0.15,
    zoom_range=0.20,
    horizontal_flip=True,
    brightness_range=[0.8, 1.2]
)

validation_datagen = ImageDataGenerator(
    preprocessing_function=tf.keras.applications.mobilenet_v2.preprocess_input,
    validation_split=0.20
)

# 3. Load training data
train_data = train_datagen.flow_from_directory(
    DATASET_DIR,
    target_size=IMAGE_SIZE,
    batch_size=BATCH_SIZE,
    class_mode="categorical",
    subset="training",
    seed=SEED
)

# 4. Load validation data
validation_data = validation_datagen.flow_from_directory(
    DATASET_DIR,
    target_size=IMAGE_SIZE,
    batch_size=BATCH_SIZE,
    class_mode="categorical",
    subset="validation",
    seed=SEED,
    shuffle=False
)

# 5. Load pretrained MobileNetV2
base_model = tf.keras.applications.MobileNetV2(
    input_shape=(160, 160, 3),
    include_top=False,
    weights="imagenet"
)

# Freeze pretrained layers
base_model.trainable = False

# 6. Build transfer learning model
inputs = layers.Input(shape=(160, 160, 3))

x = base_model(inputs, training=False)
x = layers.GlobalAveragePooling2D()(x)
x = layers.Dense(128, activation="relu")(x)
x = layers.Dropout(0.4)(x)

outputs = layers.Dense(
    train_data.num_classes,
    activation="softmax"
)(x)

model = models.Model(inputs, outputs)

# 7. Compile
model.compile(
    optimizer=tf.keras.optimizers.Adam(learning_rate=0.0001),
    loss="categorical_crossentropy",
    metrics=["accuracy"]
)

model.summary()

# 8. Callbacks
callbacks = [
    tf.keras.callbacks.EarlyStopping(
        monitor="val_loss",
        patience=4,
        restore_best_weights=True
    ),
    tf.keras.callbacks.ModelCheckpoint(
        "models/leaf_mobilenet_best.keras",
        monitor="val_accuracy",
        save_best_only=True
    )
]

# 9. Train
history = model.fit(
    train_data,
    validation_data=validation_data,
    epochs=EPOCHS,
    callbacks=callbacks
)

# 10. Save final model
Path("models").mkdir(exist_ok=True)

model.save("models/leaf_mobilenet_final.keras")

# 11. Save class names
class_names = {
    int(index): name
    for name, index in train_data.class_indices.items()
}

with open("models/leaf_mobilenet_classes.json", "w") as file:
    json.dump(class_names, file, indent=4)

# 12. Evaluate best model
best_model = tf.keras.models.load_model(
    "models/leaf_mobilenet_best.keras"
)

loss, accuracy = best_model.evaluate(validation_data)

print("\nMobileNetV2 Training Completed!")
print(f"Best Validation Accuracy: {accuracy * 100:.2f}%")
print("Best model: models/leaf_mobilenet_best.keras")
