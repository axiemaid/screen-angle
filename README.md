# Screen Angle Detector

Extract halftone screen angle from a black channel image.

## Input → Output

- **Input:** black channel PNG (from [black-channel](https://github.com/axiemaid/black-channel))
- **Output:** screen angle (degrees), period (px), FFT visualization

## Why

The halftone screen angle is set by the printing press — the physical orientation of the screening screen. Same card from same print run = same angle (±0.5°). Different print run = different angle (can differ by 10-60°).

One number. One fingerprint.

## Method

1. FFT of the black channel image
2. Find the dominant frequency peak in the halftone band (periods 20-60px)
3. Screen angle = `atan2(fy, fx) mod 90°` (90° symmetry — halftone rosettes repeat every 90°)

## Usage

```python
from screen import extract_screen_angle
result = extract_screen_angle(black_image)
print(result['angle'])  # → 73.1°
```

```bash
python3 screen.py black.png --output fft.png
```

## Web Demo

```bash
npm install && node server.cjs
# → http://localhost:3065
```

Drop a black channel image, get the angle + FFT visualization.

## Dependencies

- Python 3, OpenCV, NumPy
- Node.js + Express (for web demo only)

## License

MIT
