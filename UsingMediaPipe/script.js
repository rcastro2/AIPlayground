    import { PoseLandmarker, FilesetResolver, DrawingUtils } 
      from "https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@latest";

    const video = document.getElementById("webcam");
    const canvas = document.getElementById("output_canvas");
    const ctx = canvas.getContext("2d");
    let poseLandmarker;
    let lastVideoTime = -1;

    // 1. Preload the eye image outside the loop
    const eyeImg = new Image();
    eyeImg.src = "eye.png";
    const EYE_SIZE = 40;

    const gloveImg = new Image();
    gloveImg.src = "glove.png";
    const GLOVE_SIZE = 160;

    const POSE_LANDMARK_NAMES = [
        "Nose",             // 0
        "Left Eye Inner",   // 1
        "Left Eye",         // 2
        "Left Eye Outer",   // 3
        "Right Eye Inner",  // 4
        "Right Eye",        // 5
        "Right Eye Outer",  // 6
        "Left Ear",         // 7
        "Right Ear",        // 8
        "Mouth Left",       // 9
        "Mouth Right",      // 10
        "Left Shoulder",    // 11
        "Right Shoulder",   // 12
        "Left Elbow",       // 13
        "Right Elbow",      // 14
        "Left Wrist",       // 15
        "Right Wrist",      // 16
        "Left Pinky",       // 17
        "Right Pinky",      // 18
        "Left Index",       // 19
        "Right Index",      // 20
        "Left Thumb",       // 21
        "Right Thumb",      // 22
        "Left Hip",         // 23
        "Right Hip",        // 24
        "Left Knee",        // 25
        "Right Knee",       // 26
        "Left Ankle",       // 27
        "Right Ankle",      // 28
        "Left Heel",        // 29
        "Right Heel",       // 30
        "Left Foot Index",  // 31
        "Right Foot Index"  // 32
    ];
    const EYE_INDICES = [2, 5];

    async function init() {
      // Load WASM binaries and model
      const vision = await FilesetResolver.forVisionTasks(
        "https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@latest/wasm"
      );
      
      poseLandmarker = await PoseLandmarker.createFromOptions(vision, {
        baseOptions: {
          modelAssetPath: `https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_heavy/float16/1/pose_landmarker_heavy.task`,
          delegate: "GPU"
        },
        runningMode: "VIDEO",
        numPoses: 1,
        minPoseDetectionConfidence: 0.8, // Minimum score for initial pose detection
        minPosePresenceConfidence: 0.8,  // Minimum score for pose presence
        minTrackingConfidence: 0.8      // Minimum score for frame-to-frame tracking
      });

      // Request webcam access
      const stream = await navigator.mediaDevices.getUserMedia({ video: { width: 640, height: 480 } });
      video.srcObject = stream;
      video.addEventListener("loadeddata", predictWebcam);
    }

    async function predictWebcam() {
      canvas.width = video.videoWidth;
      canvas.height = video.videoHeight;

      if (video.currentTime !== lastVideoTime) {
        lastVideoTime = video.currentTime;
        const results = await poseLandmarker.detectForVideo(video, performance.now());

        ctx.clearRect(0, 0, canvas.width, canvas.height);
        ctx.fillStyle = "#FF0000";
        ctx.font = "bold 12px Arial";
 
        const drawingUtils = new DrawingUtils(ctx);

        if (results.landmarks) {
          for (const landmark of results.landmarks) {
            //console.log(landmark)
            processLandmarks(landmark);
            
            
            // Draw skeleton connections and joint keypoints
            //drawingUtils.drawConnectors(landmark, PoseLandmarker.POSE_CONNECTIONS);
            //drawingUtils.drawLandmarks(landmark, { radius: 4, color: "#FF0000" });
          }
        }
      }
      requestAnimationFrame(predictWebcam);
    }

    function processLandmarks(landmark){
        for(let i = 0; i < landmark.length; i++){
            let pos = landmark[i];
            //console.log(pos)
            // Convert normalized coordinates (0.0 to 1.0) into canvas pixels
            const x = (1 - pos.x) * canvas.width;
            const y = pos.y * canvas.height;
            // if(i == 0){
            //     ctx.beginPath();
            //     // Draw an oval: width 20px (radiusX: 10), height 10px (radiusY: 5)
            //     ctx.ellipse(x, y-25, 70, 80, 0, 0, 2 * Math.PI);
                
            //     ctx.fillStyle = "#AAF";
            //     ctx.fill();
            //     ctx.strokeStyle = "#000000";
            //     ctx.stroke();
            //     ctx.fillStyle = "#000000";
            // }

            if(i == 15 || i == 16){
                // 2. Draw eye.png centered over eye landmarks once loaded
                if (gloveImg.complete) {
                    ctx.drawImage(
                        gloveImg,
                        x - GLOVE_SIZE / 2,
                        y - GLOVE_SIZE ,
                        GLOVE_SIZE,
                        GLOVE_SIZE
                    );
                }
            }


            if (EYE_INDICES.includes(i)) {
                // 2. Draw eye.png centered over eye landmarks once loaded
                if (eyeImg.complete) {
                    ctx.drawImage(
                        eyeImg,
                        x - EYE_SIZE / 2,
                        y - EYE_SIZE / 2,
                        EYE_SIZE,
                        EYE_SIZE
                    );
                }
            }else{
                ctx.fillText(i.toString(), x, y);
            }
            
            
           
            
        }
    }

    init();