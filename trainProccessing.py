
import cv2

# Load image
image = cv2.imread("test.jpg")

if image is None:
    raise Exception("Could not load image. Check the filename.")

# Get actual image dimensions
height, width = image.shape[:2]
print(f"Image resolution: {width} x {height}")

# Reference resolution used to estimate crop coordinates
REFERENCE_WIDTH = 2048
REFERENCE_HEIGHT = 1538

# Crop coordinates on the reference image
X1_REF = 700
Y1_REF = 230
X2_REF = 1100
Y2_REF = 1140

# Scale coordinates to actual image resolution
scale_x = width / REFERENCE_WIDTH
scale_y = height / REFERENCE_HEIGHT

X1 = int(X1_REF * scale_x)
Y1 = int(Y1_REF * scale_y)
X2 = int(X2_REF * scale_x)
Y2 = int(Y2_REF * scale_y)

# Crop screw
screw_crop = image[Y1:Y2, X1:X2]

# Draw crop boundary on original image
display = image.copy()
cv2.rectangle(display, (X1, Y1), (X2, Y2), (0, 255, 0), 8)

# Display images
cv2.imshow("Full Image - Crop Area", display)
cv2.imshow("Screw Crop", screw_crop)

# Save crop
cv2.imwrite("screw_crop.jpg", screw_crop)


print(f"Crop coordinates: ({X1}, {Y1}) to ({X2}, {Y2})")
print("Saved screw_crop.jpg")

cv2.waitKey(0)
cv2.destroyAllWindows()
