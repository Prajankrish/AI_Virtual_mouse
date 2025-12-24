# ⚡ Quick Start - AI Virtual Mouse (Backend Only)

## 🚀 Get Started in 30 Seconds

### 1️⃣ Install Dependencies
```bash
cd backend
pip install -r requirements.txt
```

### 2️⃣ Run Application
```bash
python virtual_mouse_standalone.py
```

### 3️⃣ Use Your Hand as Mouse
- **Raise index finger** → Move cursor
- **Pinch (index + middle)** → Left click
- **Show middle finger** → Right click
- **Peace sign** → Scroll
- Press **U** to smooth out / **D** to speed up
- Press **Q** to quit

---

## 🎮 Quick Controls

| Action | How To |
|--------|--------|
---

## 📹 What You'll See

A live video window showing:
- ✅ Your hand with hand landmark points
- ✅ Real-time FPS counter
- ✅ Current gesture being recognized
- ✅ Colored feedback circles when interacting

---

## 🎯 Hand Gestures Reference

```
Gesture          Visual           Action
──────────────────────────────────────────
Index Only       👆              Move cursor
Index+Middle     👌              Left click
Middle Only      🖕              Right click
Peace Sign       ✌️              Scroll
Fist             ✊              Pause/Standby
Palm             ✋              Standby
```

---

## ⌨️ Keyboard Controls

| Key | Effect |
|-----|--------|
| **U** | Increase smoothing (max 15) |
| **D** | Decrease smoothing (min 1) |
| **Q** | Quit application |

---

## ⚙️ Adjust Smoothing

**Smoothing = Speed of cursor response**

- **Lower (1-3)**: Faster, more jittery
- **Medium (5-8)**: Balanced (default)
- **Higher (10-15)**: Smoother, slower response

While running, press **U** or **D** to adjust!

---

## 🔧 Change Settings (Code)

Edit `virtual_mouse_standalone.py`:

```python
self.smoothening = 7                    # Cursor smoothness
self.scroll_sensitivity = 5             # Scroll speed
self.click_distance_threshold = 40      # Click sensitivity
self.right_click_threshold = 35         # Right-click sensitivity
```

---

## 🎥 Tips for Best Experience

✅ Good lighting = better hand detection  
✅ Keep hand visible and clear  
✅ Find your smoothing sweet spot  
✅ Takes a few minutes to get comfortable  
✅ Practice different hand positions  

---

## ❓ Troubleshooting

| Problem | Solution |
|---------|----------|
| Hand not detected | Better lighting, clear view |
| Too slow | Press D key multiple times |
| Too jittery | Press U key multiple times |
| Clicks not working | Bring fingers closer |
| Camera won't open | Check permissions, try camera_index=1 |

---

## 📁 Project Files

**Essential**:
- `virtual_mouse_standalone.py` ⭐
- `HandTrackingModule.py`
- `requirements.txt`

**Legacy** (not used):
- `app.py`
- `virtual_mouse.py`

---

## 💡 Pro Tips

- Keep hand in frame center for best tracking
- Use smooth, deliberate movements
- Let smoothing handle micro-adjustments
- Pinch slowly for more reliable clicks
- Use peace sign steadily for scrolling

---

## 🚀 Next Steps

1. Explore the code
2. Understand hand landmarks
3. Learn gesture detection
4. Customize thresholds
5. Add new gestures or features

---

## 🆘 Need Help?

Documentation files:
- `README.md` - Overview
- `README_BACKEND_ONLY.md` - Configuration
- `BACKEND_IMPLEMENTATION_GUIDE.md` - Technical guide
- `ARCHITECTURE_DECISION.md` - Design rationale

---

**Run now:**
```bash
cd backend && python virtual_mouse_standalone.py
```

**Enjoy!** ✋🖱️
