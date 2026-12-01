"""
Screen Angle Detector — extract halftone screen angle from a black channel image.

Input: black channel PNG (from black-channel tool)
Output: screen angle (degrees, mod 90°), period (px), FFT visualization

Method: FFT → find dominant halftone frequency peak → angle = atan2(fy, fx) mod 90°

The halftone screen angle is set by the printing press. Same card = same angle (±0.5°).
Different print run = different angle (can differ by 10-60°).
"""

import numpy as np
import cv2


def extract_screen_angle(black_channel, viz=False):
    """
    Extract halftone screen angle from black channel via FFT.

    Args:
        black_channel: (H, W) — grayscale black ink density
        viz: return FFT visualization image

    Returns:
        dict with angle (deg, 0-90), period (px), magnitude, snr
    """
    img = black_channel.astype(np.float64)
    h, w = img.shape

    img = img - img.mean()
    hann_2d = np.outer(np.hanning(h), np.hanning(w))
    img = img * hann_2d

    f = np.fft.fft2(img)
    fshift = np.fft.fftshift(f)
    magnitude = np.abs(fshift)

    cy, cx = h // 2, w // 2
    y_grid, x_grid = np.ogrid[:h, :w]
    dist = np.sqrt((y_grid - cy)**2 + (x_grid - cx)**2)

    # Halftone band: periods 20-60px → freq distances
    min_dist = min(h, w) / 60
    max_dist = min(h, w) / 20
    magnitude[dist < min_dist] = 0
    magnitude[dist > max_dist] = 0

    max_idx = np.unravel_index(np.argmax(magnitude), magnitude.shape)
    py, px = max_idx
    fy = (py - cy) / h
    fx = (px - cx) / w
    freq_r = np.sqrt(fx**2 + fy**2)

    if freq_r < 1e-6:
        angle, period, peak_mag = 0.0, 0.0, 0.0
    else:
        angle = np.degrees(np.arctan2(fy, fx)) % 90  # mod 90: halftone rosette symmetry
        period = 1.0 / freq_r
        peak_mag = magnitude[py, px]

    median_mag = np.median(magnitude[magnitude > 0]) if np.any(magnitude > 0) else 1
    snr = peak_mag / (median_mag + 1e-8)

    result = {'angle': float(angle), 'period': float(period),
              'magnitude': float(peak_mag), 'snr': float(snr)}

    if viz:
        viz_img = _fft_viz(magnitude, max_idx, cy, cx)
        return result, viz_img
    return result


def _fft_viz(magnitude, peak_idx, cy, cx):
    h, w = magnitude.shape
    mag_log = np.log(magnitude + 1)
    mag_norm = cv2.normalize(mag_log, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)
    viz = cv2.resize(mag_norm, (512, 512), interpolation=cv2.INTER_CUBIC)
    viz = cv2.cvtColor(viz, cv2.COLOR_GRAY2BGR)

    py, px = peak_idx
    sx, sy = 512.0 / w, 512.0 / h
    pk_x, pk_y = int(px * sx), int(py * sy)

    cv2.line(viz, (256, 256), (pk_x, pk_y), (0, 0, 255), 2)
    cv2.circle(viz, (pk_x, pk_y), 8, (0, 255, 0), 2)
    cv2.circle(viz, (256, 256), 4, (255, 0, 0), -1)

    angle = np.degrees(np.arctan2((py - cy) / h, (px - cx) / w)) % 90
    cv2.putText(viz, f"{angle:.1f}°", (pk_x + 12, pk_y - 5),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
    return viz


if __name__ == '__main__':
    import sys, os

    if len(sys.argv) < 2:
        print("Usage: python3 screen.py <black_channel.png> [--output fft.png]")
        sys.exit(1)

    inp = sys.argv[1]
    black = cv2.imread(inp, cv2.IMREAD_GRAYSCALE)
    if black is None:
        print(f"Error: cannot read {inp}")
        sys.exit(1)

    result, viz = extract_screen_angle(black, viz=True)
    print(f"Angle:  {result['angle']:.1f}°")
    print(f"Period: {result['period']:.1f} px")
    print(f"SNR:    {result['snr']:.1f}")

    out = None
    for i, a in enumerate(sys.argv):
        if a == '--output' and i + 1 < len(sys.argv):
            out = sys.argv[i + 1]
    if not out:
        out = os.path.splitext(inp)[0] + '-fft.png'
    cv2.imwrite(out, viz)
    print(f"FFT visualization: {out}")
