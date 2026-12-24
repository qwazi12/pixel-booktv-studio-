Second pass complete. Eli’s design is unchanged. The new `eli-light` layer adds wet cloth, directional lighting, contour weight, droplets, reflection and contact-aware shadows.

- [Still with Eli](still-with-eli.png) · [Empty still](still.png)
- [Enlarged crops](crops.png) · [Five motion frames](motion.png) · [480 px comparison](mini.png)
- [Station](sheet-station.png) · [Train](sheet-train.png) · [Props](sheet-props.png)
- [Code](place.py) · [Layers](layers/) · [Drawing lessons](LESSON.md)

**Coat grey:** Median 207. About 75% of visible coat pixels fall between 185 and 235, including pencil lines and wet shadows.

**`graphite()` remains faintly** on casements, paving, track bed, bogies, bench and lamps. The sky, plaster and carriage surfaces use separately authored strokes.

**Checks passed:** Art gate, unchanged character raster, reproducible layers and pixel-perfect recomposition of both stills.

**Weakest area:** The raised fingers at 10.5 s still lose some separation against the bright window. Continuous playback remains unverified.