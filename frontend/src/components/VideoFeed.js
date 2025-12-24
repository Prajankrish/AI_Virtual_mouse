import React, { useEffect, useRef, useState } from "react";
import "./VideoFeed.css";

const VideoFeed = () => {
  const canvasRef = useRef(null);
  const [isRunning, setIsRunning] = useState(false);
  const [error, setError] = useState(null);
  const [status, setStatus] = useState("stopped");
  const frameIntervalRef = useRef(null);

  useEffect(() => {
    return () => {
      if (frameIntervalRef.current) {
        clearInterval(frameIntervalRef.current);
      }
    };
  }, []);

  const fetchAndDisplayFrame = async () => {
    try {
      const response = await fetch("http://localhost:5000/frame");
      if (!response.ok) {
        throw new Error("Failed to fetch frame");
      }

      const blob = await response.blob();
      const url = URL.createObjectURL(blob);
      const img = new Image();

      img.onload = () => {
        const canvas = canvasRef.current;
        if (canvas) {
          const ctx = canvas.getContext("2d");
          ctx.drawImage(img, 0, 0);
        }
        URL.revokeObjectURL(url);
      };

      img.onerror = () => {
        URL.revokeObjectURL(url);
      };

      img.src = url;
    } catch (err) {
      console.error("Error fetching frame:", err);
    }
  };

  const startVideoFeed = async () => {
    try {
      setError(null);
      const res = await fetch("http://localhost:5000/start", {
        method: "POST",
      });

      if (res.ok) {
        setIsRunning(true);
        setStatus("running");

        // Start fetching frames continuously (~30 FPS)
        if (frameIntervalRef.current) {
          clearInterval(frameIntervalRef.current);
        }
        frameIntervalRef.current = setInterval(fetchAndDisplayFrame, 33);
      } else {
        setError("Failed to start video feed");
      }
    } catch (err) {
      setError(`Error: ${err.message}`);
      console.error("Error starting video:", err);
    }
  };

  const stopVideoFeed = async () => {
    try {
      if (frameIntervalRef.current) {
        clearInterval(frameIntervalRef.current);
        frameIntervalRef.current = null;
      }

      const res = await fetch("http://localhost:5000/stop", {
        method: "POST",
      });

      if (res.ok) {
        setIsRunning(false);
        setStatus("stopped");
        const canvas = canvasRef.current;
        if (canvas) {
          const ctx = canvas.getContext("2d");
          ctx.fillStyle = "#000000";
          ctx.fillRect(0, 0, canvas.width, canvas.height);
        }
      }
    } catch (err) {
      console.error("Error stopping video:", err);
    }
  };

  return (
    <div className="video-feed-container">
      <div className="video-wrapper">
        <h2>📹 Hand Tracking Video Feed</h2>

        <div className="status-bar">
          <div className={`status-indicator ${status}`}></div>
          <span className="status-text">
            Status: <strong>{status.toUpperCase()}</strong>
          </span>
        </div>

        {error && <div className="error-message">⚠️ {error}</div>}

        <div className="video-container">
          <canvas
            ref={canvasRef}
            width={640}
            height={480}
            className="video-feed"
            style={{ backgroundColor: "#000" }}
          />
          {!isRunning && (
            <div className="placeholder">
              <div className="placeholder-content">
                <p>📷 Click 'Start' to begin hand tracking</p>
              </div>
            </div>
          )}
        </div>

        <div className="controls">
          <button
            onClick={startVideoFeed}
            disabled={isRunning}
            className="btn btn-start"
          >
            ▶️ Start
          </button>
          <button
            onClick={stopVideoFeed}
            disabled={!isRunning}
            className="btn btn-stop"
          >
            ⏹️ Stop
          </button>
        </div>

        <div className="info-text">
          <p>
            💡 <strong>Tips:</strong> Place your hand in the frame, show different
            gestures (Move, Pinch to click, Middle finger for right-click, Peace
            sign to scroll)
          </p>
        </div>
      </div>
    </div>
  );
};

export default VideoFeed;
