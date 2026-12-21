# 2d-ray-tracing-optics

Interactive 2D ray-tracing simulator for thick spherical lenses with chromatic dispersion (Python / NumPy / Matplotlib)

# Interactive 2D Geometrical Optics Simulator

Interactive 2D ray-tracing simulator for thick spherical lenses built in Python using NumPy and Matplotlib. Designed to display exact vector refraction, spherical and chromatic aberrations, and multi-lens optical systems in real time.

## Features

- **Exact Vector Ray Tracing:** Ray-circle intersection and 2D vector Snell–Descartes refraction (including total internal reflection handling), without relying on the Gauss' approximation (paraxial approx.).
- **Chromatic Dispersion:** Wavelength-dependent refractive index modeled via Cauchy's equation $n(\lambda) = A + B/\lambda^2$ across the RGB wavelengths.
- **Multi-Lens Optical Bench:** Supports up to two lenses dynamically sorted along the optical axis (`OpticalSystem`).
- **Interactive Controls:**
  - **Left-click & drag:** Move and select lenses along the optical axis.
  - **Right-click:** Place a point light source anywhere in the scene.
  - **Sliders:** Adjust refractive index $n$, radii of curvature $|R_1|, |R_2|$, thickness $e$, and Cauchy dispersion $B$ in real time.
  - **Buttons:** Reset the light source to parallel beam, toggle converging/diverging lens type, and switch between 1 and 2 lenses.
- **Live Quantitative Readout:** Displays the paraxial focal length $f'$ (Gullstrand's formula) and longitudinal chromatic aberration $`\Delta f' = f'_{\text{red}} - f'_{\text{blue}}`$ for the selected lens.

## Physics Model

1. **Vector Snell–Descartes Law:** At each spherical diopter, the refracted unit direction $\vec{t}$ is computed from the incident direction $\vec{i}$ and surface normal $\vec{n}$ using exact vector projection.
2. **Cauchy's Dispersion Formula:**
   $$n(\lambda) = n_0 + \frac{B}{\lambda^2}$$
3. **Gullstrand's Thick Lens Formula (Paraxial Reference):**
   $$\frac{1}{f'(\lambda)} = (n(\lambda) - 1)\left[\frac{1}{R_1} - \frac{1}{R_2} + \frac{(n(\lambda) - 1)e}{n(\lambda) R_1 R_2}\right]$$

## Architecture

- `optics.py` — Pure physics engine (`Ray`, `SphericalDiopter`, `ThickLens`, `OpticalSystem`).
- `plot.py` — Matplotlib rendering utilities for lenses and rays.
- `main.py` — Event-driven interactive loop (mouse callbacks, sliders, buttons, live HUD).

## Future Improvements

- **Full Object–Image Ray Tracing:** Extend the simulator to trace extended objects (including virtual ray extensions) to directly visualize real and virtual image formation, magnification, and image inversion.

## Documentation

- [Technical Note: 2D Ray Tracing & Chromatic Dispersion](2d_ray_tracing_technical_note.pdf)
