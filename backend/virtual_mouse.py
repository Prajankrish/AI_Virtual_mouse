import cv2
import numpy as np
import HandTrackingModule as htm
import time
import autopy


class VirtualMouse:
    def __init__(self, camera_index=0):
        # Camera settings
        self.wCam, self.hCam = 640, 480
        self.frameR = 100  # Frame Reduction
        self.smoothening = 7  # Smoothing factor (lower = faster response)
        self.scroll_sensitivity = 5
        
        # Mouse position tracking
        self.pTime = 0
        self.plocX, self.plocY = 0, 0
        self.clocX, self.clocY = 0, 0
        
        # Camera setup
        self.cap = cv2.VideoCapture(camera_index)
        self.cap.set(3, self.wCam)
        self.cap.set(4, self.hCam)
        self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)  # Reduce buffer for lower latency
        
        # Hand detection
        self.detector = htm.handDetector(maxHands=1)
        self.wScr, self.hScr = autopy.screen.size()
        
        # Metrics
        self.fps = 0
        self.detection_confidence = 0
        self.current_gesture = "None"
        self.click_distance_threshold = 40
        self.right_click_threshold = 35
        
        # State tracking
        self.last_click_time = 0
        self.click_cooldown = 0.5
        self.last_right_click_time = 0
        self.right_click_cooldown = 0.5
        
    def detect_gesture(self, fingers, lmList):
        """Detect hand gesture from finger positions"""
        if not lmList:
            return "None"
        
        # Count fingers up
        fingers_up = sum(fingers)
        
        # Fist (all fingers down)
        if fingers_up == 0:
            return "Fist"
        
        # Palm (all fingers up)
        if fingers_up == 5:
            return "Palm"
        
        # Index finger only (moving mode)
        if fingers[1] == 1 and fingers[2] == 0 and fingers[3] == 0 and fingers[4] == 0:
            return "Move"
        
        # Index + Middle (click mode)
        if fingers[1] == 1 and fingers[2] == 1 and fingers[3] == 0 and fingers[4] == 0:
            return "Pinch"
        
        # Middle finger only (right click)
        if fingers[1] == 0 and fingers[2] == 1 and fingers[3] == 0 and fingers[4] == 0:
            return "RightClick"
        
        # Peace sign / scroll
        if fingers[1] == 1 and fingers[2] == 1 and fingers[3] == 0 and fingers[4] == 0:
            return "Scroll"
        
        return "Custom"
    
    def process_frame(self):
        """Process a single frame and return annotated image"""
        success, img = self.cap.read()
        if not success:
            return None
        
        # Find hands
        img = self.detector.findHands(img)
        lmList, bbox = self.detector.findPosition(img)
        
        if len(lmList) != 0:
            fingers = self.detector.fingersUp()
            gesture = self.detect_gesture(fingers, lmList)
            self.current_gesture = gesture
            
            # Draw interaction frame
            cv2.rectangle(img, (self.frameR, self.frameR), 
                         (self.wCam - self.frameR, self.hCam - self.frameR),
                         (255, 0, 255), 2)
            
            # Get finger positions
            x1, y1 = lmList[8][1:]  # Index finger
            x2, y2 = lmList[12][1:]  # Middle finger
            
            # MOVE MODE - Only index finger
            if gesture == "Move":
                # Simple touchpad mode: map camera coordinates directly to screen
                # Right on camera = Left on screen (mirror effect)
                x3 = np.interp(x1, (self.frameR, self.wCam - self.frameR), (self.wScr, 0))
                y3 = np.interp(y1, (self.frameR, self.hCam - self.frameR), (0, self.hScr))
                
                # Exponential smoothing for responsiveness
                alpha = 1.0 / self.smoothening
                self.clocX = self.plocX + (x3 - self.plocX) * alpha
                self.clocY = self.plocY + (y3 - self.plocY) * alpha
                
                # Move mouse
                autopy.mouse.move(self.clocX, self.clocY)
                cv2.circle(img, (x1, y1), 15, (255, 0, 255), cv2.FILLED)
                self.plocX, self.plocY = self.clocX, self.clocY
            
            # CLICK MODE - Index + Middle fingers (pinch)
            elif gesture == "Pinch":
                length, img, lineInfo = self.detector.findDistance(8, 12, img)
                
                # Left click
                if length < self.click_distance_threshold:
                    current_time = time.time()
                    if current_time - self.last_click_time > self.click_cooldown:
                        cv2.circle(img, (lineInfo[4], lineInfo[5]), 15, (0, 255, 0), cv2.FILLED)
                        autopy.mouse.click()
                        self.last_click_time = current_time
            
            # RIGHT CLICK MODE - Middle finger only
            elif gesture == "RightClick":
                if len(lmList) > 12:
                    x2, y2 = lmList[12][1:]
                    # Get ring finger position for distance
                    if len(lmList) > 16:
                        x3, y3 = lmList[16][1:]
                        length = np.hypot(x2 - x3, y2 - y3)
                        
                        if length < self.right_click_threshold:
                            current_time = time.time()
                            if current_time - self.last_right_click_time > self.right_click_cooldown:
                                cv2.circle(img, (x2, y2), 15, (0, 0, 255), cv2.FILLED)
                                autopy.mouse.click(button='right')
                                self.last_right_click_time = current_time
            
            # SCROLL MODE - Using hand height
            elif gesture == "Scroll":
                # Get hand center height
                hand_height = bbox[1]  # Top of hand
                scroll_direction = "Up" if hand_height < self.hCam // 2 else "Down"
                
                # Scroll wheel (positive up, negative down)
                scroll_amount = self.scroll_sensitivity if hand_height < self.hCam // 2 else -self.scroll_sensitivity
                autopy.mouse.scroll(scroll_amount)
                
                cv2.circle(img, (x1, y1), 15, (0, 255, 255), cv2.FILLED)
                cv2.putText(img, f"Scroll: {scroll_direction}", (x1, y1 - 30),
                           cv2.FONT_HERSHEY_PLAIN, 2, (0, 255, 255), 2)
        
        # Display metrics
        self.cTime = time.time()
        self.fps = 1 / (self.cTime - self.pTime) if (self.cTime - self.pTime) > 0 else 0
        self.pTime = self.cTime
        
        # Draw FPS and gesture
        cv2.putText(img, f"FPS: {int(self.fps)}", (20, 50), 
                   cv2.FONT_HERSHEY_PLAIN, 3, (255, 0, 0), 3)
        cv2.putText(img, f"Gesture: {self.current_gesture}", (20, 100),
                   cv2.FONT_HERSHEY_PLAIN, 2, (0, 255, 255), 2)
        
        return img
    
    def release(self):
        """Release camera resources"""
        self.cap.release()
        cv2.destroyAllWindows()
    
    def get_metrics(self):
        """Return current metrics"""
        return {
            "fps": int(self.fps),
            "gesture": self.current_gesture,
            "smoothening": self.smoothening,
            "scroll_sensitivity": self.scroll_sensitivity
        }
    
