import cv2
import numpy as np

class ButtonUI:
    def __init__(self, pos, size, text, color=(100, 100, 100)):
        self.pos = pos
        self.size = size
        self.text = text
        self.color = color
        self.clicked = False
        
    def draw(self, img):
        """Draw button on image"""
        x, y = self.pos
        w, h = self.size
        
        # Button background
        cv2.rectangle(img, (x, y), (x + w, y + h), self.color, cv2.FILLED)
        cv2.rectangle(img, (x, y), (x + w, y + h), (255, 255, 255), 2)
        
        # Button text
        text_size = cv2.getTextSize(self.text, cv2.FONT_HERSHEY_SIMPLEX, 1, 2)[0]
        text_x = x + (w - text_size[0]) // 2
        text_y = y + (h + text_size[1]) // 2
        
        cv2.putText(img, self.text, (text_x, text_y), 
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
        
        return img
    
    def is_clicked(self, pos):
        """Check if button is clicked"""
        x, y = self.pos
        w, h = self.size
        px, py = pos
        
        if x < px < x + w and y < py < y + h:
            return True
        return False

def create_calculator_buttons():
    """Create calculator button layout"""
    buttons = []
    button_size = (80, 60)
    margin = 10
    start_x, start_y = 50, 150
    
    # Number buttons (0-9)
    button_layout = [
        ['7', '8', '9', '/'],
        ['4', '5', '6', '*'],
        ['1', '2', '3', '-'],
        ['C', '0', '=', '+']
    ]
    
    for row_idx, row in enumerate(button_layout):
        for col_idx, btn_text in enumerate(row):
            x = start_x + col_idx * (button_size[0] + margin)
            y = start_y + row_idx * (button_size[1] + margin)
            
            # Color coding
            if btn_text.isdigit():
                color = (70, 70, 70)  # Numbers
            elif btn_text in ['+', '-', '*', '/', '=']:
                color = (255, 165, 0)  # Operations
            elif btn_text == 'C':
                color = (255, 69, 0)  # Clear
            else:
                color = (100, 100, 100)  # Default
                
            buttons.append(ButtonUI((x, y), button_size, btn_text, color))
    
    return buttons

def draw_display(img, text, pos=(50, 50), size=(350, 80)):
    """Draw calculator display"""
    x, y = pos
    w, h = size
    
    # Display background
    cv2.rectangle(img, (x, y), (x + w, y + h), (30, 30, 30), cv2.FILLED)
    cv2.rectangle(img, (x, y), (x + w, y + h), (255, 255, 255), 2)
    
    # Display text
    font_scale = 1.5
    text_size = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, font_scale, 2)[0]
    
    # Right align text
    text_x = x + w - text_size[0] - 10
    text_y = y + (h + text_size[1]) // 2
    
    cv2.putText(img, text, (text_x, text_y), 
               cv2.FONT_HERSHEY_SIMPLEX, font_scale, (0, 255, 0), 2)
    
    return img

def draw_gesture_info(img, gesture, pos=(450, 50)):
    """Draw current gesture information"""
    x, y = pos
    
    # Background
    cv2.rectangle(img, (x, y), (x + 180, y + 100), (50, 50, 50), cv2.FILLED)
    cv2.rectangle(img, (x, y), (x + 180, y + 100), (255, 255, 255), 2)
    
    # Title
    cv2.putText(img, "Gesture:", (x + 10, y + 25), 
               cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
    
    # Gesture
    cv2.putText(img, str(gesture), (x + 10, y + 55), 
               cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2)
    
    return img

def draw_instructions(img, pos=(450, 170)):
    """Draw gesture instructions"""
    x, y = pos
    instructions = [
        "Gestures:",
        "0-5: Numbers",
        "Thumb+Index: +",
        "Index+Middle: -", 
        "Thumb+Pinky: *",
        "Pinky: /",
        "Fist: =",
        "Open Palm: Clear"
    ]
    
    # Background
    bg_height = len(instructions) * 25 + 20
    cv2.rectangle(img, (x, y), (x + 180, y + bg_height), (50, 50, 50), cv2.FILLED)
    cv2.rectangle(img, (x, y), (x + 180, y + bg_height), (255, 255, 255), 2)
    
    for i, instruction in enumerate(instructions):
        text_y = y + 20 + i * 25
        font_size = 0.7 if i == 0 else 0.5
        color = (255, 255, 0) if i == 0 else (255, 255, 255)
        cv2.putText(img, instruction, (x + 10, text_y), 
                   cv2.FONT_HERSHEY_SIMPLEX, font_size, color, 1)
    
    return img

def create_blank_image(width=800, height=600):
    """Create blank image for calculator UI"""
    img = np.zeros((height, width, 3), dtype=np.uint8)
    img[:] = (40, 40, 40)  # Dark gray background
    return img

def add_title(img, title="Gesture Calculator", pos=(50, 30)):
    """Add title to the image"""
    x, y = pos
    cv2.putText(img, title, (x, y), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255, 255, 255), 2)
    return img

def draw_fps(img, fps, pos=(10, 30)):
    """Draw FPS counter"""
    cv2.putText(img, f"FPS: {int(fps)}", pos, cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
    return img