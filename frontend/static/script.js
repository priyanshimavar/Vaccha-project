// Dark/Light Mode Toggle
function toggleTheme() {
  document.body.classList.toggle('dark');
}

// Element References
const webcam = document.getElementById('webcam');
const canvas = document.getElementById('overlay');
const ctx = canvas.getContext('2d');
const outputText = document.getElementById('outputText');

// Backend API URL (Ensure your FastAPI server is running on this port)
const API_URL = 'http://localhost:8000/translate';

// Webcam Access
navigator.mediaDevices.getUserMedia({ video: true })
  .then(stream => {
    webcam.srcObject = stream;
    // Wait until video metadata loads to match canvas size to video resolution
    webcam.onloadedmetadata = () => {
      canvas.width = webcam.videoWidth;
      canvas.height = webcam.videoHeight;
      // Start processing frames once the video is ready
      setInterval(processFrame, 300); // 300ms = ~3 FPS to avoid overloading the server
    };
  })
  .catch(err => {
    console.error("Error accessing webcam: ", err);
    outputText.innerText = "Webcam access denied or unavailable.";
  });


// Capture frame and send to backend
async function processFrame() {
  if (webcam.readyState !== webcam.HAVE_ENOUGH_DATA) return;

  // 1. Draw current video frame to an offscreen canvas to extract the image
  const offscreenCanvas = document.createElement('canvas');
  offscreenCanvas.width = canvas.width;
  offscreenCanvas.height = canvas.height;
  const offscreenCtx = offscreenCanvas.getContext('2d');
  offscreenCtx.drawImage(webcam, 0, 0, canvas.width, canvas.height);

  // 2. Convert canvas to Blob (image file)
  offscreenCanvas.toBlob(async (blob) => {
    if (!blob) return;

    // 3. Prepare FormData for FastAPI
    const formData = new FormData();
    formData.append('file', blob, 'frame.jpg');

    try {
      // 4. Send to Backend
      const response = await fetch(API_URL, {
        method: 'POST',
        body: formData
      });
      
      const data = await response.json();

      // 5. Update UI based on response
      if (data.status === 'success') {
        outputText.innerText = data.translation;
        drawLandmarks(data.landmarks);
      } else {
        // Clear canvas if no hands detected
        ctx.clearRect(0, 0, canvas.width, canvas.height);
      }
    } catch (error) {
      console.error("API Communication Error:", error);
    }
  }, 'image/jpeg', 0.8);
}

// Draw MediaPipe landmarks on the canvas
function drawLandmarks(landmarks) {
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  
  if (!landmarks || landmarks.length === 0) return;

  ctx.fillStyle = '#ff0000'; // Red dots
  ctx.strokeStyle = '#00ff00'; // Green lines
  ctx.lineWidth = 2;

  // MediaPipe returns normalized coordinates (0.0 to 1.0)
  // We must multiply by canvas dimensions to get actual pixels
  landmarks.forEach(lm => {
    const x = lm.x * canvas.width;
    const y = lm.y * canvas.height;

    ctx.beginPath();
    ctx.arc(x, y, 4, 0, 2 * Math.PI);
    ctx.fill();
  });
}

// Text-to-Speech
function speakText() {
  const text = outputText.innerText;
  if (!text || text === "Waiting for sign input..." || text === "?") return;
  
  const speech = new SpeechSynthesisUtterance(text);
  window.speechSynthesis.speak(speech);
}