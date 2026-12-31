# Assignment 0 - OpenGL Basics

## Overview

This assignment is designed to help you set up OpenGL and related libraries, run the course tutorial code to verify your setup, and modify it to create new shapes.

## Tasks

### 1. Run the Tutorial Code

* Clone the tutorial repository:

  ```bash
  git clone https://github.com/paragchaudhuri/cs475-tutorials
  ```
* Follow the `README` instructions to compile and run **Tutorial 0**. Ensure the output shows an OpenGL version `>= 3.2`.
* Follow the `README` instructions to compile and run **Tutorial 1**. Ensure a purple triangle is displayed on the screen.

### 2. Modify the Tutorial Code

* **Window Title:** Identify the line in `01_triangle.cpp` that sets the window title and change it to:

  ```text
  CS675 Submission of <rollnumber_of_partner1>+<rollnumber_of_partner2>
  ```
* **Triangle Color:** Edit `01_triangle.cpp` to change the triangle's color to any shade of yellow. Verify that it compiles and renders correctly with the updated title.
* **New Shapes (`shapes.cpp`):**
  * Make a copy of `01_triangle.cpp` named `shapes.cpp`.
  * Modify it to draw two non-overlapping shapes side by side (in any color):
    1. A filled rectangle.
    2. A complex shape of your choice with **5 or more vertices**.
  * Since OpenGL draws using triangles, construct these shapes using `GL_TRIANGLES`, `GL_TRIANGLE_STRIP`, or `GL_TRIANGLE_FAN`.
  * Use the same window title as `01_triangle.cpp`.
* **Makefile:** Update the `Makefile` so running `make` builds both executables: `01_triangle` and `shapes`.
* **README:** Add the title `"CS675 Assignment 0 Submission by <rollnumber_of_partner1>+<rollnumber_of_partner2>"` at the top, list any sources/references used, and include screenshots of both programs.

## Marking Scheme (Total: 70 Marks)

* **10 marks:** Correct window title for both programs
* **10 marks:** Yellow-colored triangle
* **20 marks:** Rectangle of any color
* **20 marks:** Complex shape with 5 or more vertices
* **10 marks:** Correctly edited `README` file with screenshots