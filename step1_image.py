from PIL import Image      #open pictures
import numpy as np         # how it is working with array etc

path = "/Users/matvii/Desktop/Project Russia/Dataset/first-source/APC/APC1.jpg"

img = Image.open(path).convert("RGB")  #  open and make 3 chanels 
arr = np.array(img)                    # picture into an array of numbers

print("shape:", arr.shape)    
print("dtype:", arr.dtype)    
print("min/max:", arr.min(), arr.max())
print("pixel [0,0]:", arr[0, 0]) 