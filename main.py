import cv2
import time
import numpy as np
from hand_detector import SimpleHandDetector
from calculator import Calculator
from utils import (create_calculator_buttons, draw_display, draw_gesture_info, 
                  draw_instructions, create_blank_image, add_title, draw_fps)

class SimpleGestureCalculator:
    def __init__(self):
        self.detector = SimpleHandDetector()
        self.calculator = Calculator()
        self.buttons = create_calculator_buttons()
        
        # Gesture timing
        self.gesture_threshold = 1.5  # Longer threshold for less accurate detection
        self.last_gesture = None
        self.gesture_start_time = 0
        self.last_action_time = 0
        self.action_cooldown = 2.0  # Longer cooldown
        
        # UI settings
        self.show_detection = True
        self.camera_width = 640
        self.camera_height = 480
        
        # Calibration
        self.calibration_frames = 0
        self.calibration_needed = 30  # frames for background learning
        
    def process_gesture(self, gesture):
        """Process recognized gesture and perform calculator action"""
        current_time = time.time()
        
        # Skip during calibration
        if self.calibration_frames < self.calibration_needed:
            return False
        
        # Check if enough time has passed since last action
        if current_time - self.last_action_time < self.action_cooldown:
            return False
            
        # Check if gesture is held long enough
        if gesture != self.last_gesture:
            self.last_gesture = gesture
            self.gesture_start_time = current_time
            return False
            
        if current_time - self.gesture_start_time < self.gesture_threshold:
            return False
            
        # Process the gesture
        action_performed = False
        
        if gesture.isdigit():
            self.calculator.add_digit(int(gesture))
            action_performed = True
        elif gesture == "+":
            self.calculator.add_operation("+")
            action_performed = True
        elif gesture == "-":
            self.calculator.add_operation("-")
            action_performed = True
        elif gesture == "*":
            self.calculator.add_operation("*")
            action_performed = True
        elif gesture == "/":
            self.calculator.add_operation("/")
            action_performed = True
        elif gesture == "=":
            self.calculator.calculate()
            action_performed = True
        elif gesture == "clear":
            self.calculator.clear()
            action_performed = True
            
        if action_performed:
            self.last_action_time = current_time
            print(f"Action performed: {gesture}")
            
        return action_performed
    
    def handle_mouse_click(self, event, x, y, flags, param):
        """Handle mouse clicks on calculator buttons"""
        if event == cv2.EVENT_LBUTTONDOWN:
            for button in self.buttons:
                if button.is_clicked((x, y)):
                    btn_text = button.text
                    
                    if btn_text.isdigit():
                        self.calculator.add_digit(int(btn_text))
                    elif btn_text in ['+', '-', '*', '/']:
                        self.calculator.add_operation(btn_text)
                    elif btn_text == '=':
                        self.calculator.calculate()
                    elif btn_text == 'C':
                        self.calculator.clear()
    
    def draw_calibration_info(self, img):
        """Draw calibration progress"""
        remaining = self.calibration_needed - self.calibration_frames
        progress = (self.calibration_frames / self.calibration_needed) * 100
        
        # Background
        cv2.rectangle(img, (10, 10), (400, 80), (50, 50, 50), cv2.FILLED)
        cv2.rectangle(img, (10, 10), (400, 80), (255, 255, 255), 2)
        
        # Text
        cv2.putText(img, "Calibrating background...", (20, 35), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        cv2.putText(img, f"Progress: {progress:.0f}% ({remaining} frames left)", (20, 60), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1)
        
        return img
    
    def run(self):
        """Main application loop"""
        cap = cv2.VideoCapture(0)
        cap.set(3, self.camera_width)
        cap.set(4, self.camera_height)
        
        # FPS calculation
        prev_time = 0
        
        print("OpenCV-Only Gesture Calculator Started!")
        print("Controls:")
        print("- Hold hand gestures for input (simpler detection)")
        print("- Click buttons with mouse for precise input")
        print("- Press 'q' to quit")
        print("- Press 'd' to toggle detection visualization")
        print("- Press 'r' to reset calculator")
        print("- Press 'c' to recalibrate background")
        print("\nCalibrating background - keep your hand out of frame...")
        
        while True:
            success, img = cap.read()
            if not success:
                break
                
            img = cv2.flip(img, 1)  # Mirror image
            
            # Calculate FPS
            current_time = time.time()
            fps = 1 / (current_time - prev_time) if prev_time > 0 else 0
            prev_time = current_time
            
            # Calibration phase
            if self.calibration_frames < self.calibration_needed:
                img = self.draw_calibration_info(img)
                self.calibration_frames += 1
                cv2.imshow("Gesture Calculator", img)
                cv2.waitKey(1)
                continue
            
            # Detect hand gestures
            gesture, img_with_overlay, features = self.detector.get_gesture(img)
            
            # Map to calculator operations
            calc_gesture = self.detector.map_gesture_to_calculator(gesture)
            
            # Process gesture
            if calc_gesture != "none":
                self.process_gesture(calc_gesture)
            
            # Create UI image
            ui_img = create_blank_image(900, 600)  # Wider for more info
            ui_img = add_title(ui_img, "OpenCV Gesture Calculator")
            
            # Draw calculator display
            display_text = self.calculator.get_display()
            ui_img = draw_display(ui_img, display_text)
            
            # Draw calculator buttons
            for button in self.buttons:
                ui_img = button.draw(ui_img)
            
            # Draw gesture info
            ui_img = draw_gesture_info(ui_img, f"{gesture} -> {calc_gesture}")
            
            # Modified instructions for OpenCV version
            self.draw_opencv_instructions(ui_img, (450, 170))
            
            # Draw FPS
            ui_img = draw_fps(ui_img, fps)
            
            # Camera feed
            if self.show_detection:
                camera_img = cv2.resize(img_with_overlay, (300, 225))
            else:
                camera_img = cv2.resize(img, (300, 225))
                
            ui_img[350:575, 550:850] = camera_img
            
            # Add camera label
            cv2.putText(ui_img, "Camera Feed", (550, 340), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
            
            # Add hand info
            if features:
                info_y = 580
                cv2.putText(ui_img, f"Area: {features.get('area', 0):.0f}", (450, info_y), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)
                cv2.putText(ui_img, f"Solidity: {features.get('solidity', 0):.2f}", (580, info_y), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)
            
            # Show the interface
            cv2.imshow("Gesture Calculator", ui_img)
            
            # Set mouse callback
            cv2.setMouseCallback("Gesture Calculator", self.handle_mouse_click)
            
            # Handle keyboard input
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                break
            elif key == ord('d'):
                self.show_detection = not self.show_detection
                print(f"Detection visualization: {'ON' if self.show_detection else 'OFF'}")
            elif key == ord('r'):
                self.calculator.clear()
                print("Calculator reset")
            elif key == ord('c'):
                self.calibration_frames = 0
                print("Recalibrating - keep hand out of frame...")
            elif key == ord('h'):
                self.print_help()
                
        cap.release()
        cv2.destroyAllWindows()
    
    def draw_opencv_instructions(self, img, pos):
        """Draw OpenCV-specific instructions"""
        x, y = pos
        instructions = [
            "OpenCV Gestures:",
            "Fist: = (equals)",
            "1 finger: 1",
            "2 fingers: 2", 
            "3 fingers: 3",
            "4 fingers: 4",
            "Open hand: Clear",
            "Point: + (add)",
            "",
            "Note: Less accurate",
            "than MediaPipe"
        ]
        
        # Background
        bg_height = len(instructions) * 22 + 20
        cv2.rectangle(img, (x, y), (x + 180, y + bg_height), (50, 50, 50), cv2.FILLED)
        cv2.rectangle(img, (x, y), (x + 180, y + bg_height), (255, 255, 255), 2)
        
        for i, instruction in enumerate(instructions):
            if instruction == "":
                continue
            text_y = y + 18 + i * 22
            font_size = 0.6 if i == 0 else 0.4
            color = (255, 255, 0) if i == 0 else (255, 255, 255)
            if "Note:" in instruction:
                color = (0, 255, 255)
            cv2.putText(img, instruction, (x + 10, text_y), 
                       cv2.FONT_HERSHEY_SIMPLEX, font_size, color, 1)
        
        return img
        
    def print_help(self):
        """Print help information"""
        print("\n" + "="*50)
        print("OPENCV GESTURE CALCULATOR HELP")
        print("="*50)
        print("HAND GESTURES (Basic Detection):")
        print("  Closed Fist: = (equals)")
        print("  1 Finger: Number 1")
        print("  2 Fingers: Number 2")
        print("  3 Fingers: Number 3")
        print("  4 Fingers: Number 4")
        print("  Open Hand: Clear")
        print("  Pointing: + (addition)")
        print("\nKEYBOARD CONTROLS:")
        print("  'q': Quit application")
        print("  'd': Toggle detection visualization")
        print("  'r': Reset calculator")
        print("  'c': Recalibrate background")
        print("  'h': Show this help")
        print("\nTIPS:")
        print("  - Use good lighting")
        print("  - Keep steady background")
        print("  - Hold gestures longer")
        print("  - Use mouse for precision")
        print("="*50 + "\n")

def main():
    """Main function"""
    try:
        app = SimpleGestureCalculator()
        app.run()
    except KeyboardInterrupt:
        print("\nApplication interrupted by user")
    except Exception as e:
        print(f"Error: {e}")
        print("Make sure your camera is connected and working")
    finally:
        cv2.destroyAllWindows()

if __name__ == "__main__":
    main()