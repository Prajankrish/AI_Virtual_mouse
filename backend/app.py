from flask import Flask, Response, jsonify, request
from flask_cors import CORS
import threading, time, cv2, numpy as np
from virtual_mouse import VirtualMouse

app = Flask(__name__)
CORS(app)

vm = VirtualMouse()
running = False

def gen_frames():
    global running
    while True:
        if not running:
            time.sleep(0.1)
            continue
        
        frame = vm.process_frame()
        if frame is None:
            time.sleep(0.01)
            continue
        # Use JPEG quality 80 for faster encoding without much quality loss
        ret, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 80])
        if not ret:
            continue
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + buffer.tobytes() + b'\r\n')

@app.route('/video_feed')
def video_feed():
    return Response(gen_frames(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/frame')
def get_frame():
    """Get a single frame as JPEG"""
    global running
    if not running:
        return "Not running", 503
    
    frame = vm.process_frame()
    if frame is None:
        return "No frame available", 500
    # Use JPEG quality 80 for faster encoding without much quality loss
    ret, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 80])
    if not ret:
        return "Failed to encode frame", 500
    return Response(buffer.tobytes(), mimetype='image/jpeg')

@app.route('/start', methods=['POST'])
def start():
    global running
    running = True
    return jsonify({"status": "started"})

@app.route('/stop', methods=['POST'])
def stop():
    global running
    running = False
    vm.release()
    return jsonify({"status": "stopped"})

@app.route('/metrics', methods=['GET'])
def get_metrics():
    """Get real-time metrics"""
    metrics = vm.get_metrics()
    return jsonify(metrics)

@app.route('/config', methods=['GET'])
def get_config():
    """Get current configuration"""
    return jsonify({
        "smoothening": vm.smoothening,
        "scroll_sensitivity": vm.scroll_sensitivity,
        "click_distance_threshold": vm.click_distance_threshold,
        "right_click_threshold": vm.right_click_threshold,
        "frameR": vm.frameR
    })

@app.route('/set_config', methods=['POST'])
def set_config():
    """Update configuration settings"""
    data = request.json
    
    if "smoothening" in data:
        vm.smoothening = max(1, int(data["smoothening"]))
    if "scroll_sensitivity" in data:
        vm.scroll_sensitivity = max(1, int(data["scroll_sensitivity"]))
    if "click_distance_threshold" in data:
        vm.click_distance_threshold = max(10, int(data["click_distance_threshold"]))
    if "right_click_threshold" in data:
        vm.right_click_threshold = max(10, int(data["right_click_threshold"]))
    if "frameR" in data:
        vm.frameR = max(10, int(data["frameR"]))
    
    return jsonify({
        "status": "config updated",
        "config": {
            "smoothening": vm.smoothening,
            "scroll_sensitivity": vm.scroll_sensitivity,
            "click_distance_threshold": vm.click_distance_threshold,
            "right_click_threshold": vm.right_click_threshold,
            "frameR": vm.frameR
        }
    })

@app.route('/gestures', methods=['GET'])
def get_gestures():
    """Get available gestures and their descriptions"""
    gestures = {
        "Move": "Hold index finger up to move mouse",
        "Pinch": "Index + Middle together to left click",
        "RightClick": "Middle finger only to right click",
        "Scroll": "Peace sign to scroll",
        "Fist": "Make a fist to pause",
        "Palm": "Open palm for standby"
    }
    return jsonify(gestures)

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "running": running,
        "fps": vm.fps,
        "current_gesture": vm.current_gesture
    })

if __name__ == '__main__':
    app.run(host="0.0.0.0", port=5000, debug=False)
