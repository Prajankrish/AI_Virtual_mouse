import React, { useState, useEffect } from "react";
import "./ControlPanel.css";

const ControlPanel = () => {
  const [config, setConfig] = useState({
    smoothening: 7,
    scroll_sensitivity: 5,
    click_distance_threshold: 40,
    right_click_threshold: 35,
    frameR: 100,
  });

  const [metrics, setMetrics] = useState({
    fps: 0,
    gesture: "None",
  });

  const [gestures, setGestures] = useState({});
  const [loading, setLoading] = useState(true);

  // Fetch initial config and gestures
  useEffect(() => {
    const fetchInitialData = async () => {
      try {
        const [configRes, gesturesRes] = await Promise.all([
          fetch("http://localhost:5000/config"),
          fetch("http://localhost:5000/gestures"),
        ]);

        if (configRes.ok) {
          const configData = await configRes.json();
          setConfig(configData);
        }

        if (gesturesRes.ok) {
          const gesturesData = await gesturesRes.json();
          setGestures(gesturesData);
        }

        setLoading(false);
      } catch (err) {
        console.error("Error fetching initial data:", err);
        setLoading(false);
      }
    };

    fetchInitialData();
  }, []);

  // Poll metrics every 500ms
  useEffect(() => {
    const metricsInterval = setInterval(async () => {
      try {
        const res = await fetch("http://localhost:5000/metrics");
        if (res.ok) {
          const data = await res.json();
          setMetrics(data);
        }
      } catch (err) {
        console.error("Error fetching metrics:", err);
      }
    }, 500);

    return () => clearInterval(metricsInterval);
  }, []);

  const handleConfigChange = async (key, value) => {
    const newValue = Math.max(1, parseInt(value) || 1);
    const updatedConfig = { ...config, [key]: newValue };
    setConfig(updatedConfig);

    try {
      const res = await fetch("http://localhost:5000/set_config", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ [key]: newValue }),
      });

      if (!res.ok) {
        console.error("Error updating config");
      }
    } catch (err) {
      console.error("Error:", err);
    }
  };

  if (loading) {
    return <div className="control-panel">Loading...</div>;
  }

  return (
    <div className="control-panel">
      <h2>🎮 Virtual Mouse Control Panel</h2>

      {/* Metrics Section */}
      <div className="section metrics-section">
        <h3>📊 Live Metrics</h3>
        <div className="metric-box">
          <span>FPS:</span>
          <span className="metric-value">{metrics.fps}</span>
        </div>
        <div className="metric-box">
          <span>Current Gesture:</span>
          <span className={`gesture-badge ${metrics.gesture.toLowerCase()}`}>
            {metrics.gesture}
          </span>
        </div>
      </div>

      {/* Settings Section */}
      <div className="section settings-section">
        <h3>⚙️ Settings</h3>

        <div className="setting-group">
          <label htmlFor="smoothening">
            🖱️ Smoothening (Cursor Smoothness)
          </label>
          <div className="slider-container">
            <input
              id="smoothening"
              type="range"
              min="1"
              max="15"
              value={config.smoothening}
              onChange={(e) =>
                handleConfigChange("smoothening", e.target.value)
              }
              className="slider"
            />
            <span className="value-display">{config.smoothening}</span>
          </div>
          <small>Higher = Smoother but slower response</small>
        </div>

        <div className="setting-group">
          <label htmlFor="scroll_sensitivity">
            ⬆️ Scroll Sensitivity
          </label>
          <div className="slider-container">
            <input
              id="scroll_sensitivity"
              type="range"
              min="1"
              max="15"
              value={config.scroll_sensitivity}
              onChange={(e) =>
                handleConfigChange("scroll_sensitivity", e.target.value)
              }
              className="slider"
            />
            <span className="value-display">{config.scroll_sensitivity}</span>
          </div>
          <small>Higher = More scroll per gesture</small>
        </div>

        <div className="setting-group">
          <label htmlFor="click_distance_threshold">
            👉 Click Distance Threshold
          </label>
          <div className="slider-container">
            <input
              id="click_distance_threshold"
              type="range"
              min="10"
              max="80"
              value={config.click_distance_threshold}
              onChange={(e) =>
                handleConfigChange("click_distance_threshold", e.target.value)
              }
              className="slider"
            />
            <span className="value-display">{config.click_distance_threshold}</span>
          </div>
          <small>Lower = Easier to click</small>
        </div>

        <div className="setting-group">
          <label htmlFor="right_click_threshold">
            👆 Right Click Threshold
          </label>
          <div className="slider-container">
            <input
              id="right_click_threshold"
              type="range"
              min="10"
              max="80"
              value={config.right_click_threshold}
              onChange={(e) =>
                handleConfigChange("right_click_threshold", e.target.value)
              }
              className="slider"
            />
            <span className="value-display">{config.right_click_threshold}</span>
          </div>
          <small>Lower = Easier to right click</small>
        </div>

        <div className="setting-group">
          <label htmlFor="frameR">
            📐 Interaction Frame Area
          </label>
          <div className="slider-container">
            <input
              id="frameR"
              type="range"
              min="10"
              max="200"
              value={config.frameR}
              onChange={(e) => handleConfigChange("frameR", e.target.value)}
              className="slider"
            />
            <span className="value-display">{config.frameR}</span>
          </div>
          <small>Bigger = Larger interactive area</small>
        </div>
      </div>

      {/* Gestures Guide */}
      <div className="section gestures-section">
        <h3>✋ Gesture Guide</h3>
        <div className="gestures-list">
          {Object.entries(gestures).map(([gesture, description]) => (
            <div key={gesture} className="gesture-item">
              <strong>{gesture}</strong>
              <p>{description}</p>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

export default ControlPanel;
