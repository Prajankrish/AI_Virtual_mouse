import React from "react";
import VideoFeed from "./components/VideoFeed";
import ControlPanel from "./components/ControlPanel";
import "./app.css";

function App() {
  return (
    <div className="app-container">
      <header className="app-header">
        <h1>🖱️ AI Virtual Mouse</h1>
        <p>Control your mouse with hand gestures using AI</p>
      </header>

      <div className="app-content">
        <div className="video-section">
          <VideoFeed />
        </div>
        <div className="control-section">
          <ControlPanel />
        </div>
      </div>

      <footer className="app-footer">
        <p>
          💡 Powered by MediaPipe | Built with React & Flask | Version 2.0
        </p>
      </footer>
    </div>
  );
}

export default App;
