import cv2
import mediapipe as mp
import numpy as np
import math
import random
from flask import Flask, render_template, Response

# 1. Flask App Object definition (Crucial step)
app = Flask(__name__)

class ChaosParticle:
    def __init__(self, x, y, size_base):
        self.x = x
        self.y = y
        self.vx = random.uniform(-3, 3)
        self.vy = random.uniform(-6, -1)
        self.life = 1.0
        self.decay = random.uniform(0.05, 0.09)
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

mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    max_num_hands=2,
    min_detection_confidence=0.6,
    min_tracking_confidence=0.6
)
particles = []

def generate_frames():
    global particles
    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    
    ret, frame = cap.read()
    if not ret: return
    h, w, c = frame.shape
    plasma_buffer = np.zeros((h, w, 3), dtype=np.float32)
    M_rise = np.float32([[1, 0, 0], [0, 1, -2]])

    while True:
        success, frame = cap.read()
        if not success: break
        
        frame = cv2.flip(frame, 1)
        h, w, c = frame.shape
        image_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = hands.process(image_rgb)

        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                wrist = get_pt(hand_landmarks.landmark[0], w, h)
                mcp9 = get_pt(hand_landmarks.landmark[9], w, h)
                
                hand_size = max(10, math.sqrt((wrist[0]-mcp9[0])**2 + (wrist[1]-mcp9[1])**2))
                tips = [4, 8, 12, 16, 20]
                palm = mcp9
                
                for tip_idx in tips:
                    pt = get_pt(hand_landmarks.landmark[tip_idx], w, h)
                    for _ in range(random.randint(1, 2)):
                        particles.append(ChaosParticle(pt[0], pt[1], hand_size * 0.08))
                
                for _ in range(3):
                    angle = random.uniform(0, math.pi * 2)
                    radius = random.uniform(0, hand_size * 0.3)
                    ox = math.cos(angle) * radius
                    oy = math.sin(angle) * radius
                    particles.append(ChaosParticle(palm[0] + ox, palm[1] + oy, hand_size * 0.18))

        plasma_buffer = cv2.warpAffine(plasma_buffer, M_rise, (w, h))
        temp_layer = np.zeros_like(plasma_buffer)
        alive_particles = []
        
        for p in particles:
            if p.update():
                alive_particles.append(p)
                a = p.life
                x, y = int(p.x), int(p.y)
                if 0 <= x < w and 0 <= y < h:
                    cv2.circle(temp_layer, (x, y), int(p.size * 1.3), (10 * a, 10 * a, 100 * a), -1)
                    cv2.circle(temp_layer, (x, y), int(p.size * 0.8), (20 * a, 20 * a, 230 * a), -1)
                    cv2.circle(temp_layer, (x, y), int(p.size * 0.3), (200 * a, 200 * a, 255 * a), -1)

        particles = alive_particles
        plasma_buffer += temp_layer
        plasma_buffer = cv2.GaussianBlur(plasma_buffer, (5, 5), 0)
        plasma_buffer *= 0.75

        plasma_visual = np.clip(plasma_buffer, 0, 255).astype(np.uint8)
        output_frame = cv2.add(frame, plasma_visual)

        if len(particles) > 400:
            particles = particles[-250:]

        ret, buffer = cv2.imencode('.jpg', output_frame)
        frame_bytes = buffer.tobytes()
        
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/video_feed')
def video_feed():
    return Response(generate_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)