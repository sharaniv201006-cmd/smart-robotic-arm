import cv2
import numpy as np
import base64

def generate_synthetic_image(is_defect=False):
    """
    Generate a synthetic top-down 400x400 image of an item on a conveyor belt.
    If is_defect is True, the item will have a missing corner or be mis-shaped.
    """
    img = np.ones((400, 400, 3), dtype=np.uint8) * 200  # Light gray conveyor background
    cv2.rectangle(img, (0, 0), (400, 400), (50, 50, 50), 10) # dark border

    # Draw the main object (Blue rectangle)
    center = (200, 200)
    w, h = 160, 100
    
    if is_defect:
        # Defective object (broken shape, e.g. a missing chunk)
        pts = np.array([
            [center[0] - w//2, center[1] - h//2],
            [center[0] + w//2, center[1] - h//2],
            [center[0] + w//2, center[1] + h//2],
            [center[0] + w//4, center[1] + h//2], # Missing chunk 
            [center[0] + w//4, center[1] + h//4],
            [center[0] - w//4, center[1] + h//4],
            [center[0] - w//4, center[1] + h//2],
            [center[0] - w//2, center[1] + h//2]
        ])
        cv2.fillPoly(img, [pts], (255, 100, 100)) # Blueish object
    else:
        # Perfect object
        top_left = (center[0] - w//2, center[1] - h//2)
        bottom_right = (center[0] + w//2, center[1] + h//2)
        cv2.rectangle(img, top_left, bottom_right, (255, 100, 100), -1)
    
    # Add some noise to make it slightly realistic
    noise = np.random.normal(0, 10, img.shape).astype(np.uint8)
    img = cv2.add(img, noise)
    
    return img

def inspect_image(image_bytes=None):
    """
    Process an image to detect defects using geometrical contour analysis.
    Returns analysis dict with base64 encoded result image.
    """
    if image_bytes is None:
        # Default to synthetic generating for testing/demo
        img = generate_synthetic_image(is_defect=np.random.choice([True, False], p=[0.4, 0.6]))
    else:
        np_arr = np.frombuffer(image_bytes, np.uint8)
        img = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)

    original = img.copy()
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    
    # Apply Gaussian Blur and threshold
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    _, thresh = cv2.threshold(blurred, 150, 255, cv2.THRESH_BINARY_INV)
    
    # Find Contours
    contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    status = "PASS"
    defect_reason = "None"
    target_coord = None
    
    if contours:
        # Get the largest contour assuming it's the item
        c = max(contours, key=cv2.contourArea)
        area = cv2.contourArea(c)
        perimeter = cv2.arcLength(c, True)
        
        # Calculate circularity/solidity or bounding rect comparison to find defects
        rect = cv2.minAreaRect(c)
        box = cv2.boxPoints(rect)
        box = np.int64(box)
        box_area = cv2.contourArea(box)
        
        fill_ratio = area / box_area if box_area > 0 else 0
        
        # Draw bounding box (green for pass, red for defect)
        color = (0, 255, 0)
        
        # Ideal rectangle fill_ratio should be near 1.0. A missing chunk drops it.
        if fill_ratio < 0.90:
            status = "DEFECT"
            defect_reason = "Shape Deformation / Missing Chunk"
            color = (0, 0, 255)
            
            # Use moments to calculate centroid of the defect for IK targeting
            M = cv2.moments(c)
            if M["m00"] != 0:
                cX = int(M["m10"] / M["m00"])
                cY = int(M["m01"] / M["m00"])
                target_coord = {"x": cX, "y": cY, "z": 0.0}
                
                # Draw targeting crosshair
                cv2.drawMarker(original, (cX, cY), (0, 0, 255), cv2.MARKER_CROSS, 20, 2)
                cv2.putText(original, f"TARGET ({cX},{cY})", (cX + 10, cY - 10), 
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 2)
            
        cv2.drawContours(original, [box], 0, color, 2)
        cv2.putText(original, f"Status: {status}", (20, 30), 
                    cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)
        if status == "DEFECT":
            cv2.putText(original, defect_reason, (20, 60), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
            
    # Encode output image base64
    _, buffer = cv2.imencode('.jpg', original)
    img_b64 = base64.b64encode(buffer).decode('utf-8')
    
    return {
        "status": status,
        "defect_reason": defect_reason,
        "target_coord": target_coord,
        "image_b64": img_b64
    }

if __name__ == "__main__":
    res = inspect_image()
    print(res["status"], res["defect_reason"])
