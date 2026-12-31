# Assignment 1 - Modelling

## Overview

Create two interactive **LEGO minifigure** models in OpenGL using a hierarchical transformation tree, complete with keyboard controls to manipulate their joints and poses.

## Tasks

### 1. Modelling & Hierarchy

* **Geometry:** Choose any two minifigures and build them directly in OpenGL using primitives (cuboids, cylinders, etc., all tessellated into triangles). **External 3D modelling tools (e.g., Blender, Maya, 3DS Max) are not allowed.**
* **Minimum Body Parts:** Each minifigure must have at least:
  * Head, neck, torso
  * 2 arms, 2 hands
  * 2 legs, 2 feet
  * *(Additional geometry/details are optional and encouraged.)*
* **Buffers:** Design appropriate VBOs and VAOs, encapsulating each rigid body part in a VBO.
* **Hierarchy:** Design a hierarchical tree of transformation matrices. *Note: This basic hierarchy cannot be changed in Assignment 2, so plan ahead for animation.*
* **Degrees of Freedom (DOF):**
  * **Root Node:** 6 DOFs (3 rotation, 3 translation) to orient and move the entire model.
  * **Joints:** At least 1 DOF each at the shoulders, hip-leg joints, knees, and neck. (You may add more DOFs for future animation needs.)

### 2. Rendering & Interaction

* **Appearance:** Assign flat colors to each part of the models and render them against a black background. (Lighting and textures will be added in Assignment 2.)
* **Initial View:** Set the default viewing direction so the entire active minifigure is clearly visible and well-sized on startup.
* **Executable:** Compilation must produce an executable named `a1-model-minifig`.
* **Controls:**
  * Pressing `C` or `c` toggles between displaying Minifigure 1 and Minifigure 2 (the currently displayed figure is the *active* model).
  * Map separate keys to control every DOF of the active model.
  * *(Recommended)* Add a key to reset all DOFs to their default values.

### 3. Report (`README.md`)

Include the following in your `README.md`:

* Explanation of design choices.
* Complete keymap bindings.
* Diagram of the hierarchical model tree for each minifigure.
* Screenshots of both rendered minifigures.

## Marking Scheme (Total: 600 Marks)

* **150 marks:** Creating Minifigure 1 with all required body parts
* **150 marks:** Creating Minifigure 2 with all required body parts
* **100 marks:** Working key mappings for all DOFs in both minifigures
* **50 marks:** Coloring each part of both minifigures
* **50 marks:** Screenshots of rendered models in the report
* **100 marks:** Report (keymap, design choices, and hierarchical trees)