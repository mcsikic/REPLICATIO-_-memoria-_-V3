"""
emotional_protocol_adapter.py
-----------------------------
Thin adapter for your existing server route (/process_svg).

Usage (inside your Flask/FastAPI route):
    from emotional_protocol_adapter import process_svg_file

    generated_files, explanation = process_svg_file(
        input_path=uploaded_svg_path,
        emotion=request.form.get("emotion", "anxiety"),
        intensity=0.7,
        out_dir="generated_svgs",
        stages=4
    )
Return:
    generated_files: List[str]  # filenames saved under out_dir
    explanation: str            # compact human-readable log
"""
from __future__ import annotations

from pathlib import Path
from typing import List, Tuple

from emotional_engine import transform_svg_bytes

def process_svg_file(
    input_path: str,
    emotion: str,
    intensity: float = 0.7,
    randomness: float = 0.5,
    stages: int = 4,
    out_dir: str = "generated_svgs"
) -> Tuple[List[str], str]:
    Path(out_dir).mkdir(parents=True, exist_ok=True)
    with open(input_path, "rb") as f:
        svg_bytes = f.read()

    outputs, expl = transform_svg_bytes(svg_bytes, emotion=emotion, intensity=intensity, randomness=randomness, stages=stages)

    basenm = Path(input_path).stem
    filenames: List[str] = []
    # Include intensity in filename to avoid overwriting
    intensity_str = f"{int(intensity*100):03d}"  # Convert to 000-100 format
    for i, svg in enumerate(outputs):
        fname = f"{basenm}__{emotion}_i{intensity_str}_stage{i+1:02d}.svg"
        outp = Path(out_dir)/fname
        with open(outp, "wb") as f:
            f.write(svg)
        filenames.append(fname)

    explanation = f"EMOTION={emotion} INTENSITY={intensity} RANDOMNESS={randomness} STAGES={stages} :: " + " | ".join(expl.get("notes", []))
    return filenames, explanation