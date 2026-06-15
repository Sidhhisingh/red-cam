import cv2
import mediapipe as mp
import numpy as np
import math
import random
import base64
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

class ChaosParticle:
    def __init__(self, x, y, size_base):
        self.x = x
        self.y = y
        self.vx = random.uniform(-3, 3)
        self.vy = random.uniform(-6, -1)
        self.life = 1.0
        self.decay = random.uniform(0.04, 0.07) # Thoda slow decay taaki particles acche se dikhein
        self.size = random.uniform(size_base * 0.4, size_base * 1.0)
        self.wobble_speed = random.uniform(0.1, 0.3)
        self.wobble_offset = random.uniform(0, math.pi * 2)

    def update(self):
        self.x += self.vx + math.sin(self.life * 10.0 * self.wobble_speed + self.wobble_offset) * 3
        self.y += self.vy
        self.life -= self.decay
        return self.life > 0

def get_pt(lm, w, h):
    return int(lm.x * w), int(lm.y * h)

# MediaPipe configuration setup
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=2,
    min_detection_confidence=0.4, # 0.4 rakha hai taaki low light me bhi turant pakde
    min_tracking_confidence=0.4
)
particles = []

# Plasma buffer setup for smoke/glow rise effect
plasma_buffer = None
M_rise = np.float32([[1, 0, 0], [0, 1, -2]])

def process_single_frame(frame):
    global particles, plasma_buffer, M_rise
    
    if frame is None:
        return frame
        
    # Frame parsing and mirroring
    frame = cv2.flip(frame, 1)
    h, w, c = frame.shape
    
    # Core plasma initialization
    if plasma_buffer is None or plasma_buffer.shape != (h, w, 3):
        plasma_buffer = np.zeros((h, w, 3), dtype=np.float32)

        # CPU par load kam karne ke liye processing resolution thoda smooth karein
    frame_small = cv2.resize(frame, (320, 240))
    image_rgb = cv2.cvtColor(frame_small, cv2.COLOR_BGR2RGB)
        
    # RGB Conversion for MediaPipe tracking
    image_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(image_rgb)

    # Hand detection block
    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            wrist = get_pt(hand_landmarks.landmark[0], w, h)
            mcp9 = get_pt(hand_landmarks.landmark[9], w, h)
            
            hand_size = max(10, math.sqrt((wrist[0]-mcp9[0])**2 + (wrist[1]-mcp9[1])**2))
            tips = [4, 8, 12, 16, 20]
            palm = mcp9
            
            # Tips particles generation
            for tip_idx in tips:
                pt = get_pt(hand_landmarks.landmark[tip_idx], w, h)
                for _ in range(random.randint(1, 2)):
                    particles.append(ChaosParticle(pt[0], pt[1], hand_size * 0.08))
            
            # Palm center red aura generation
            for _ in range(3):
                angle = random.uniform(0, math.pi * 2)
                radius = random.uniform(0, hand_size * 0.3)
                ox = math.cos(angle) * radius
                oy = math.sin(angle) * radius
                particles.append(ChaosParticle(palm[0] + ox, palm[1] + oy, hand_size * 0.18))

    # Dynamic particle smoke rise layer tracking
    plasma_buffer = cv2.warpAffine(plasma_buffer, M_rise, (w, h))
    temp_layer = np.zeros_like(plasma_buffer)
    alive_particles = []
    
    for p in particles:
        if p.update():
            alive_particles.append(p)
            a = p.life
            x, y = int(p.x), int(p.y)
            if 0 <= x < w and 0 <= y < h:
                # Cinematic red layer circle configuration
                cv2.circle(temp_layer, (x, y), int(p.size * 1.3), (10 * a, 10 * a, 100 * a), -1)
                cv2.circle(temp_layer, (x, y), int(p.size * 0.8), (20 * a, 20 * a, 230 * a), -1)
                cv2.circle(temp_layer, (x, y), int(p.size * 0.3), (200 * a, 200 * a, 255 * a), -1)

    particles = alive_particles
    plasma_buffer += temp_layer
    plasma_buffer = cv2.GaussianBlur(plasma_buffer, (5, 5), 0)
    plasma_buffer *= 0.75

    # Blending processed layout with original frame
    plasma_visual = np.clip(plasma_buffer, 0, 255).astype(np.uint8)
    output_frame = cv2.add(frame, plasma_visual)

    if len(particles) > 400:
        particles = particles[-250:]

    return output_frame

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/process_magic', methods=['POST'])
def process_magic():
    try:
        data = request.get_json()
        if not data or 'image' not in data:
            return jsonify({'error': 'No image data'}), 400
            
        image_data = data['image'].split(',')[1]
        nparr = np.frombuffer(base64.b64decode(image_data), np.uint8)
        frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

        if frame is None:
            return jsonify({'error': 'Invalid matrix'}), 400

        processed_frame = process_single_frame(frame)

        _, buffer = cv2.imencode('.jpg', processed_frame, [int(cv2.IMWRITE_JPEG_QUALITY), 70])
        processed_base64 = base64.b64encode(buffer).decode('utf-8')
        
        return jsonify({'image': f"data:image/jpeg;base64,{processed_base64}"})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    import os
    port = int(os.environ.get('PORT', 5000))
    app.run(debug=True, host='0.0.0.0', port=port)