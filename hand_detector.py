import cv2
import numpy as np

class SimpleHandDetector:
    def __init__(self):
        # Background subtractor for motion detection
        self.bg_subtractor = cv2.createBackgroundSubtractorMOG2(detectShadows=False)
        self.kernel = np.ones((5, 5), np.uint8)
        
        # Gesture detection parameters
        self.gesture_area_threshold = 5000
        self.contour_area_threshold = 1000
        
        # Color ranges for skin detection (HSV)
        self.lower_skin = np.array([0, 20, 70], dtype=np.uint8)
        self.upper_skin = np.array([20, 255, 255], dtype=np.uint8)
        
    def detect_skin(self, img):
        """Detect skin color regions"""
        # Convert to HSV
        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
        
        # Create mask for skin color
        mask = cv2.inRange(hsv, self.lower_skin, self.upper_skin)
        
        # Apply morphological operations
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, self.kernel)
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, self.kernel)
        
        # Apply Gaussian blur
        mask = cv2.GaussianBlur(mask, (5, 5), 0)
        
        return mask
    
    def find_largest_contour(self, mask):
        """Find the largest contour (presumably the hand)"""
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        if not contours:
            return None, None
            
        # Find largest contour
        largest_contour = max(contours, key=cv2.contourArea)
        
        # Check if contour is large enough
        if cv2.contourArea(largest_contour) < self.contour_area_threshold:
            return None, None
            
        return largest_contour, contours
    
    def analyze_contour(self, contour):
        """Analyze contour to extract hand features"""
        if contour is None:
            return {}
        
        # Basic contour properties
        area = cv2.contourArea(contour)
        perimeter = cv2.arcLength(contour, True)
        
        # Bounding rectangle
        x, y, w, h = cv2.boundingRect(contour)
        
        # Convex hull
        hull = cv2.convexHull(contour)
        hull_area = cv2.contourArea(hull)
        
        # Convexity defects (finger gaps)
        hull_indices = cv2.convexHull(contour, returnPoints=False)
        if len(hull_indices) > 3:
            defects = cv2.convexityDefects(contour, hull_indices)
        else:
            defects = None
        
        # Calculate solidity (fullness of hand)
        solidity = area / hull_area if hull_area > 0 else 0
        
        # Aspect ratio
        aspect_ratio = w / h if h > 0 else 0
        
        return {
            'area': area,
            'perimeter': perimeter,
            'bbox': (x, y, w, h),
            'hull': hull,
            'hull_area': hull_area,
            'defects': defects,
            'solidity': solidity,
            'aspect_ratio': aspect_ratio,
            'center': (x + w//2, y + h//2)
        }
    
    def count_extended_fingers(self, contour, defects):
        """Estimate number of extended fingers using convexity defects"""
        if defects is None or len(defects) < 1:
            return 0
        
        finger_count = 0
        
        for i in range(defects.shape[0]):
            s, e, f, d = defects[i, 0]
            start = tuple(contour[s][0])
            end = tuple(contour[e][0])
            far = tuple(contour[f][0])
            
            # Calculate angle between defect points
            a = np.sqrt((end[0] - start[0])**2 + (end[1] - start[1])**2)
            b = np.sqrt((far[0] - start[0])**2 + (far[1] - start[1])**2)
            c = np.sqrt((end[0] - far[0])**2 + (end[1] - far[1])**2)
            
            # Calculate angle using cosine rule
            if b != 0 and c != 0:
                angle = np.arccos((b**2 + c**2 - a**2) / (2 * b * c))
                
                # If angle is less than 90 degrees, count as finger
                if angle <= np.pi/2 and d > 10000:  # d is distance, filter noise
                    finger_count += 1
        
        return min(finger_count, 5)  # Maximum 5 fingers
    
    def get_gesture(self, img):
        """Main gesture recognition function"""
        # Detect skin regions
        skin_mask = self.detect_skin(img)
        
        # Find hand contour
        contour, all_contours = self.find_largest_contour(skin_mask)
        
        if contour is None:
            return "none", img, {}
        
        # Analyze contour
        features = self.analyze_contour(contour)
        
        # Count fingers using convexity defects
        finger_count = self.count_extended_fingers(contour, features['defects'])
        
        # Simple gesture classification based on hand properties
        gesture = self.classify_gesture(features, finger_count)
        
        # Draw visualization
        img_with_overlay = self.draw_hand_info(img, contour, features, gesture)
        
        return gesture, img_with_overlay, features
    
    def classify_gesture(self, features, finger_count):
        """Classify gesture based on hand features"""
        solidity = features['solidity']
        aspect_ratio = features['aspect_ratio']
        
        # Simple classification rules
        if solidity > 0.9:
            return "fist"  # Very solid shape = closed fist
        elif solidity < 0.7:
            if finger_count >= 4:
                return "open_hand"  # Open palm
            elif finger_count == 3:
                return "three"
            elif finger_count == 2:
                return "two"
            elif finger_count == 1:
                return "one"
        elif 0.7 <= solidity <= 0.9:
            if aspect_ratio > 1.5:
                return "pointing"  # Elongated shape
            else:
                return f"fingers_{finger_count}"
        
        return "unknown"
    
    def draw_hand_info(self, img, contour, features, gesture):
        """Draw hand detection visualization"""
        img_copy = img.copy()
        
        # Draw contour
        cv2.drawContours(img_copy, [contour], -1, (0, 255, 0), 2)
        
        # Draw bounding box
        x, y, w, h = features['bbox']
        cv2.rectangle(img_copy, (x, y), (x + w, y + h), (255, 0, 0), 2)
        
        # Draw convex hull
        if 'hull' in features:
            cv2.drawContours(img_copy, [features['hull']], -1, (255, 255, 0), 2)
        
        # Draw center point
        center = features['center']
        cv2.circle(img_copy, center, 5, (0, 0, 255), -1)
        
        # Draw convexity defects (finger gaps)
        if features['defects'] is not None:
            for i in range(features['defects'].shape[0]):
                s, e, f, d = features['defects'][i, 0]
                start = tuple(contour[s][0])
                end = tuple(contour[e][0])
                far = tuple(contour[f][0])
                
                cv2.line(img_copy, start, end, [0, 255, 255], 2)
                cv2.circle(img_copy, far, 5, [0, 0, 255], -1)
        
        # Add gesture text
        cv2.putText(img_copy, f"Gesture: {gesture}", (10, 30), 
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
        
        # Add solidity info
        cv2.putText(img_copy, f"Solidity: {features['solidity']:.2f}", (10, 60), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
        
        return img_copy
    
    def map_gesture_to_calculator(self, gesture):
        """Map detected gestures to calculator operations"""
        gesture_map = {
            "fist": "=",
            "one": "1",
            "two": "2", 
            "three": "3",
            "fingers_4": "4",
            "open_hand": "clear",
            "pointing": "+",
            "fingers_2": "-",
            "fingers_1": "*",
            "unknown": "/"
        }
        
        return gesture_map.get(gesture, "none")