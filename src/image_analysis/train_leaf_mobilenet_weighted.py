
import tensorflow as tf
tf.data.experimental.enable_debug_mode()
import numpy as np
import json


from pathlib import Path
from sklearn.utils.class_weight import compute_class_weight
from tensorflow.keras import layers, models
from tensorflow.keras.preprocessing.image import ImageDataGenerator

# 1. Configuration
DATASET_DIR = Path("data/leaf_images/extracted/RiceLeafBD")
IMAGE_SIZE = (160, 160)
BATCH_SIZE = 32
EPOCHS = 20
SEED = 42

# 2. Data augmentation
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

# 3. Training data
train_data = train_datagen.flow_from_directory(
    DATASET_DIR,
    target_size=IMAGE_SIZE,
    batch_size=BATCH_SIZE,
    class_mode="categorical",
    subset="training",
    seed=SEED
)

# 4. Validation data
validation_data = validation_datagen.flow_from_directory(
    DATASET_DIR,
    target_size=IMAGE_SIZE,
    batch_size=BATCH_SIZE,
    class_mode="categorical",
    subset="validation",
    seed=SEED,
    shuffle=False
)

# 5. Calculate class weights
classes = np.unique(train_data.classes)

weights = compute_class_weight(
    class_weight="balanced",
    classes=classes,
    y=train_data.classes
)

class_weights = {
    int(class_id): float(weight)
    for class_id, weight in zip(classes, weights)
}

print("\nClass weights:")
print(class_weights)

# 6. Load pretrained MobileNetV2
base_model = tf.keras.applications.MobileNetV2(
    input_shape=(160, 160, 3),
    include_top=False,
    weights="imagenet"
)

base_model.trainable = False

# 7. Build model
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

# 8. Compile
model.compile(
    optimizer=tf.keras.optimizers.Adam(learning_rate=0.0001),
    loss="categorical_crossentropy",
    metrics=["accuracy"]
)

# 9. Callbacks
Path("models").mkdir(exist_ok=True)

callbacks = [
    tf.keras.callbacks.EarlyStopping(
        monitor="val_loss",
        patience=5,
        restore_best_weights=True
    ),
    tf.keras.callbacks.ModelCheckpoint(
        "models/leaf_mobilenet_weighted_best.keras",
        monitor="val_loss",
        save_best_only=True
    )
]
def weighted_generator(generator, class_weights):
    weights = np.array(
        [class_weights[i] for i in range(len(class_weights))]
    )

    while True:
        images, labels = next(generator)

        sample_weights = np.sum(labels * weights, axis=1)

        yield images, labels, sample_weights

weighted_train_data = weighted_generator(train_data, class_weights)

history = model.fit(
    weighted_train_data,
    steps_per_epoch=len(train_data),
    validation_data=validation_data,
    validation_steps=len(validation_data),
    epochs=EPOCHS,
    callbacks=callbacks
)

# 11. Load best model
best_model = tf.keras.models.load_model(
    "models/leaf_mobilenet_weighted_best.keras"
)

# 12. Evaluate
loss, accuracy = best_model.evaluate(validation_data)

print("\nWeighted MobileNetV2 Training Completed!")
print(f"Validation Accuracy: {accuracy * 100:.2f}%")

# 13. Save class names
class_names = {
    int(index): name
    for name, index in train_data.class_indices.items()
}

with open("models/leaf_mobilenet_weighted_classes.json", "w") as file:
    json.dump(class_names, file, indent=4)

print("Best model saved successfully!")
