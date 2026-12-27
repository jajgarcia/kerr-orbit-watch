# Watch preview

The [live dial](https://jajgarcia.github.io/kerr-orbit/watch/) uses the same images as Kerr Motion Edge 4.0 Test 5. Tap the center to change view or the strip below the model label to change the reflection model. The clock starts on local time and the simulated battery starts at 85%. Time and battery sliders reselect their corresponding automatic modes. Wake replays the three-second animation. Reduced motion preferences initially select Off.

The [earlier controls](https://jajgarcia.github.io/kerr-orbit/watch/classic/) preserve the interactive prototype in a standalone page. The [first mock-up](https://jajgarcia.github.io/kerr-orbit/watch/original/) is the original self-contained HTML from 1.0.

## Run locally

From the repository root, run the following commands with Python 3.9 or newer.

```sh
python3 Preview/build.py
python3 -m http.server 8080 --bind 127.0.0.1 --directory Preview
```

Open [localhost](http://127.0.0.1:8080/). The lab link points to the parent site in the hosted layout. The simulator loads only the geometry currently in use and caches up to five sets of images. The browser models the final appearance and controls. Samsung power consumption, touch dispatch, ambient behavior and animation lifetime still need testing on the watch.

## Check changes

With Python Playwright and Chromium installed, run `python3 Preview/test.py`. Optionally set CHROMIUM_PATH to an existing browser executable. The check runs a temporary loopback HTTP server, steps through all 25 geometries and exercises the tap sequence, model switch, simulated inputs, always-on mode and animation settings. The tests also open both historical previews. The motion check compares screenshots of the disk interior after two full loops and after both tap sequences. It excludes the moving seconds marker.

## Animation timing

Wear OS uses the XML animation controller to repeat a one-pass 1.5-second WebP. Browsers read the WebP loop count directly. The build script sets the ANIM count to zero for the browser copy only. This leaves the encoded frames intact. The wake timer restores the static image after three seconds. Spectrum switches leave the player mounted. Off, ambient mode and a hidden document stop playback. The dashboard reads disk offsets from Source/layout.py at build time and uses the matching two-view and three-view plot resources.

## Publish

Build first. Only the contents of Preview needed at runtime belong in the public site's watch directory. Use index.html, watch.js, style.css, assets/, classic/ and original/. The assets include the font license. Preserve the unrelated site files. Keep the watch project and all signing material out of the website.
