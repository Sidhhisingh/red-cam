Markdown
# Scarlet Witch Magic WebApp

Hey! This is a super cool project where I made a real-time web app that tracks your hands and creates Scarlet Witch style chaos magic right on your screen. 

Instead of heavy filters that lag, it uses a custom particle system to trace your fingertips and palm tightly, so the magic stays focused on your hands and doesn't blur your whole face.

## Live Preview
![Live Preview](templates/image_bdf3fb.png)
*(Yeah that's me testing it out in the browser!)*

## Cool Stuff it Does:
* **Finger Tracking:** Uses MediaPipe to track up to 2 hands smoothly at the same time.
* **Chaos Particles:** The particles don't just fly straight, they wobble using math vectors to look like real unstable magic energy.
* **Glowing Core:** Layered neon circles so it has a bright white-pink core with deep red scarlet smoke around it.
* **Smoke Drift:** The energy trails drift upwards and fade away quickly so it doesn't build a huge messy cloud on screen.
* **Flask Web Stream:** It captures frames from Python, processes the VFX, and streams it live to a simple HTML webpage.

## Tech Stack:
* **Backend:** Python & Flask
* **Computer Vision:** OpenCV & MediaPipe Hands
* **Frontend:** Simple HTML & CSS (Dark wandavision theme)
* **Math:** NumPy

## How to Run it Locally:

1. **Clone the project and go to folder:**
git clone https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
cd "red cam"


2. **Activate your Virtual Env (Venv):**
.\venv\Scripts\Activate.ps1


3. **Install the requirements:**
pip install -r requirements.txt


4. **Start the app:**
python main.py


Now just open your browser and go to: http://localhost:5000


*(Note: In requirements.txt, I used opencv-python-headless because normal opencv crashes on cloud servers like Render since they don't have display monitors. For local it runs perfectly fine!)*