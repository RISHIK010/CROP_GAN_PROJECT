import matplotlib.pyplot as plt
import tensorflow as tf
from data_loader import get_dataset

# Load data
train_dataset = get_dataset(
    data_dir="../data/real/train",
    batch_size=8,
    image_size=64,
    augment=True
)

# Get one batch
images, labels = next(iter(train_dataset))

# Convert from [-1,1] to [0,1] for display
images = (images + 1) / 2

# Plot images
plt.figure(figsize=(8, 8))
for i in range(8):
    plt.subplot(2, 4, i + 1)
    plt.imshow(images[i].permute(1, 2, 0))
    plt.axis("off")

plt.suptitle("Sample Training Images")
plt.show()
