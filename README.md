# PandaForge</br>C++ Game development framework for Panda3D

### Table Of Contents
- Prerequisites
- Starting PandaForge
- Usage Instructions

<h3 align="center">
  <a href=https://discord.gg/7bf8Z9hhMK>PandaForge Discord</a> | 
  <a href=https://discord.gg/UyepRMm>Panda3D Official Discord</a>
</h3>

## Prerequisites
**For Windows OS**  
Panda3D, Python, CMake, Visual Studio Build Tools

> **<ins>Notes:</ins>**
> - **Python:** If Panda3D is installed using its Windows SDK installer,
>   `ppython` (Panda3D's Python wrapper) is included. Otherwise, if you
>   already have Python installed, use `pip` to install Panda3D.
> - **CMake:** Included as an optional component in Visual Studio Build Tools
>   During installation, make sure to check **C++ CMake tools for Windows**.

## Starting PandaForge
- Download and extract this repository.
- Open **x64 Native Tools Command Prompt** and change the working directory to PandaForge.
  - Use the **Native Tools prompt specifically** — it puts **cmake** and **cl.exe** on the **PATH**.
- Run the build-script.
  - Run `ppython build.py` if you're using Panda3D's bundled Python, or `python build.py` if you're using a standalone Python installation.
 - The script compiles the PandaForge framework and your game code (from `PandaForge/game` folder), links them together, and outputs the resulting binaries to the `PandaForge/builds` folder.
   - On success, you should see a build-successful message and PandaForge should launch automatically.
   - If it doesn't launch automatically, the executable is located in `builds/Release`.
 
## Usage Instructions
### Viewport Navigation
| Action | Input |
|--------|-------|
| Pan    | Hold `Alt` + `Middle Mouse Button` drag |
| Rotate | Hold `Alt` + `Left Mouse Button` drag |
| Zoom   | Hold `Alt` + `Right Mouse Button` drag |

### Scripting  
`main.cpp` is the framework's entry point. It creates the PandaForge instance and handles all boilerplate initialization. Generally, you won't need to modify it — revisit it once you're comfortable with the framework basics.

Your custom code goes to `PandaForge/game` folder. The build system scans this directory for custom resources such as models, textures, sound files, and scripts.

`mygame.cpp` is your game code entry point. It must define two functions that the framework calls:

- `void on_update() {}` — called each frame (game loop update).
- `void on_event() {}` — called when an event occurs.

> **⚙️ To get started, the `PandaForge/game` folder contains a template game project. The code is well documented and serves as a reference. Additional templates are planned.**
