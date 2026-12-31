# Assignment 2 - Rendering and Animation

## Overview

Place the two LEGO minifigures from Assignment 1 into a fully modelled, textured, and lit 3D scene, and build a keyframe-based animation system to produce a short animated movie.

*Note: You must use the exact same minifigure hierarchy from Assignment 1.*

## Tasks

### 1. Model Textures

* Enhance both minifigures by adding textures to their parts.
* At least one clearly visible part on each minifigure must be textured.

### 2. Scene Modelling, Cameras, Lighting & Texturing

* **Scene Geometry:** Model an indoor or outdoor scene, scale it appropriately, and place both minifigures inside it.
* **Cameras:**
  * **Camera 1:** A perspective camera positioned to view the entire scene.
  * **Camera 2:** A 3rd-person perspective camera that follows and looks at Minifigure 1.
  * **Camera 3:** A 3rd-person perspective camera that follows and looks at Minifigure 2.
  * Add a key to toggle between all three cameras at runtime.
* **Lighting:**
  * Implement at least a **Gouraud shader** (per-pixel/Phong shading is also allowed).
  * Add at least **2 point lights** to illuminate the scene, with keys to toggle them on/off.
  * Attach a moving light (e.g., spotlight, helmet light, or torch) to each minifigure that moves with them, with keys to toggle each on/off.
  * Ensure all textures (on both the minifigures and the scene) are lit properly when lighting is enabled.
* **Environment Map:** Surround the entire scene (including all lights and cameras) with a **skybox** or **bounding sphere** using an environment map.

### 3. Animation System

* **Executable:** Compilation must produce an executable named `a2-animate-minifig` with all camera, lighting, and minifigure controls working.
* **Keyframe Format (`keyframes.txt`):**
  * A plain-text file where each line represents a keyframe with a consistent number of space-separated fields (e.g., timestamp, light states `0/1`, camera eye/lookAt vectors, minifigure root translations/rotations, and all joint angles).
  * The timestamp must be a whole number representing the frame number.
* **Authoring, Playback & Recording:**
  * Choose a frame rate (FPS) of at least **5 FPS** (e.g., 30 FPS).
  * **`S` key (Save):** Saves the current scene state as a new line in `keyframes.txt` (either prompting for a timestamp in the console or auto-incrementing by a fixed step like 10 frames).
  * **`L` key (Load):** Reads keyframes from `keyframes.txt` and prints the number of loaded keyframes to the console.
  * **`P` key (Playback):** Plays back the animation by interpolating between keyframes for each time step (skipping interpolation for discrete states like light on/off). **Must use a GLFW timer callback** rather than a global loop with `sleep()`.
  * **`R` key (Record):** Plays back the animation while capturing the OpenGL framebuffer at each frame to image files named `frame-00000.<ext>`, `frame-00001.<ext>`, etc. (Refer to Tutorial 8 for framebuffer saving code).

### 4. Movie & Report

* **Movie:**
  * Combine the saved frames into a video of **at least 60 seconds** using `ffmpeg` or `avconv`.
  * Optionally add non-copyrighted music or sound effects (e.g., via `ffmpeg` or OpenShot).
  * Upload the final video to YouTube (do not upload the video or raw frames to the repository).
* **Report (`README.md`):**
  * Details of your lighting, texture, and camera choices.
  * Complete keymap for all controls.
  * Brief story script of your animation.
  * Link to the YouTube video and a `.jpg` screenshot from the movie.

## Marking Scheme (Total: 950 Marks)

* **50 marks:** Minifigure 1 and 2 textures
* **150 marks:** Cameras 1, 2, and 3 with runtime toggle
* **50 marks:** Scene point lights + on/off toggle
* **50 marks:** Moving lights on both minifigures + on/off toggle
* **100 marks:** Indoor/outdoor scene with appropriate geometry and color
* **100 marks:** Bounding geometry (skybox/sphere) with environment map
* **50 marks:** Textures and lighting working together properly
* **50 marks:** Keyframe saving (`S`)
* **30 marks:** Keyframe loading (`L`)
* **150 marks:** Keyframe playback (`P`) with interpolation in a GLFW timer callback
* **50 marks:** Frame-saving capability (`R`)
* **50 marks:** Final movie video (60s+) and YouTube link in `README`
* **50 marks:** `README` report (lighting, camera, texture details, keymap, and story script)
* **20 marks:** Movie screenshot in `README`