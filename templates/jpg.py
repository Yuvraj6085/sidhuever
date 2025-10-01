import cv2
import numpy as np

# Load the image
img = cv2.imread("C:/Users/DELL/OneDrive/Desktop/cpp/templates/everlogo_sharpened.jpg")


# Convert to RGBA
img = cv2.cvtColor(img, cv2.COLOR_BGR2BGRA)

# Define background color to remove (e.g., white)
# Adjust tolerance if needed
lower = np.array([200, 200, 200, 0])
upper = np.array([255, 255, 255, 255])

# Create mask for background
mask = cv2.inRange(img, lower, upper)

# Set background pixels alpha to 0 (transparent)
img[mask == 255] = [255, 255, 255, 0]

# Save as PNG
cv2.imwrite("everlogo.png", img)

print("Converted to transparent PNG!")
