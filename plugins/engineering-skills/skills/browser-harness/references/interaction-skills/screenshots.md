# Screenshots

`capture_screenshot()` writes a PNG of the current viewport. The file is in **device pixels** — on a 2× display a 2296×1143 CSS viewport produces a 4592×2286 PNG.

That matters for two reasons:

1. **Click coordinates are CSS pixels.** Prefer fresh CSS coordinates from the DOM.
   For a viewport screenshot, multiply the image coordinates by the ratio of
   the CSS viewport size to the final image size on each axis. This accounts
   for device pixel ratio and resizing by `max_dim` or by the image viewer.
   For a full-page screenshot, locate the target in the current viewport
   before clicking.

2. **Some LLMs reject images > 2000 px per side.** Long sessions on 2× displays will eventually hit this. Pass `max_dim=1800` to downscale the file before it gets into the conversation:

```python
capture_screenshot("/tmp/shot.png", max_dim=1800)
```

The downscale only happens when the image actually exceeds `max_dim`, so it's safe to leave on for every shot.

Use full-page screenshots (`full=True`) only when you need to see content below the fold — they are much larger and slower than viewport-only.
