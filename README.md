# REPLICATIO memoria V1
## Emotional Memory Protocol for Multi-Plotter Drawing System

### Overview
This system processes drawings through emotional and neurological filters, creating staged transformations that can be plotted simultaneously on up to 4 AxiDraw plotters.

### System Components

#### Core Files
- `app.py` - Flask server (runs on port 8001)
- `multi_emotion_interface.html` - Web interface for control
- `axidraw_plotter_manager.py` - Multi-plotter control with pause/resume/stop
- `emotional_engine.py` - Emotional transformation engine
- `emotional_protocol_adapter.py` - Protocol adapter for emotions
- `neurological_memory_engine.py` - Neurological memory transformations
- `plotter_manager.py` - Legacy plotter management
- `vector_streamer.py` - SVG/vector utilities

### Installation

#### Requirements
```bash
pip install flask flask-cors pyaxidraw numpy svgpathtools lxml pillow
```

### Running the System

#### 1. Start the Flask Server
```bash
python3 app.py
```
The server will start on `http://localhost:8001`

#### 2. Open the Interface
Open `multi_emotion_interface.html` in your browser

#### 3. Workflow
1. **Upload SVG** - Drag and drop or click to upload
2. **Configure Parameters**:
   - Select emotion (anxiety, melancholy, euphoria, etc.)
   - Set intensity (0-1)
   - Set randomness (0-1)
   - Choose number of stages (1-4)
3. **Process** - Generates 4 staged variations
4. **Connect Plotters** - Auto-detect and connect
5. **Plot** - Send all 4 stages to plotters simultaneously

### Plotter Controls
- **Pause** - Lifts pen, stays in place
- **Resume** - Lowers pen, continues from same position
- **Stop** - Completes current line, returns to origin (0,0)

### Key Features
- Simultaneous multi-plotter operation (1-4 plotters)
- Real-time pause/resume without position loss
- Safe stop with automatic origin return
- No USB disconnection errors
- Thread-safe operation

### Directory Structure
```
REPLICATIO_memoria_V1/
├── app.py                          # Flask server
├── multi_emotion_interface.html    # Web UI
├── axidraw_plotter_manager.py     # Plotter control
├── emotional_engine.py             # Core engine
├── emotional_protocol_adapter.py   # Protocol adapter
├── neurological_memory_engine.py   # Memory engine
├── plotter_manager.py             # Legacy support
├── vector_streamer.py             # Vector utilities
├── uploads/                       # Input SVGs
├── generated_svgs/                # Output SVGs
└── README.md                      # This file
```

### Troubleshooting

#### USB Connection Lost
- The system handles this gracefully
- Stop command waits for current movement to complete
- Automatic origin return after stop

#### Plotter Not Detected
- Check USB connection
- Ensure pyaxidraw is installed
- Try unplugging and reconnecting

### Technical Notes
- Uses AxiDraw interactive mode
- Thread-safe multi-plotter control
- No `update()` calls after movement commands (follows AxiDraw best practices)
- Proper pause/resume without position loss
- Clean stop with origin return

### Version
V1.0 - Production Ready
- Stable multi-plotter control
- Reliable pause/resume/stop
- No USB disconnection issues