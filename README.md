# PandaForge</br>🕹️ Game development framework for Panda3D

<h3 align="center">
  <a href="https://discord.gg/7bf8Z9hhMK">PandaForge Discord</a>
  <strong>|</strong>
  <a href="https://discord.gg/UyepRMm">Panda3D Official Discord</a>
</h3>

## Prerequisites
- Panda3D
- Python

**Note:** If you install Panda3D using the Windows SDK installer, *ppython* (Panda3D’s bundled Python) is already included. Otherwise, if you already have Python installed, install Panda3D via *pip*, `pip install panda3d`

## Starting PandaForge
- Download PandaForge.
  - Clone this repository or download and extract the ZIP file.
- Open Command Prompt (or Terminal) and change working directory to the PandaForge folder.
- Run the build-script:
  - If using Panda3D's bundled Python: `ppython build.py`
  - If using a standalone Python installation: python `build.py`

## Creating New Project
PandaForge has a project based workflow. When you first run the `build-script`, you are prompted to enter the `index number` of an existing demo or user-project.

To load an existing project, enter the project index prefixed with `g` if it's a user-project or `d` if it's a demo. For example `g1` or `d1` to load project/demo at index `1`.

All projects go inside `PandaForge/games` folder. PandaForge recognizes individual folders inside `PandaForge/games` folder as separate projects and scans `project/resources` directory for custom resources such as models, textures, sound files, and scripts.

To create a new project:
- Create a new folder inside `PandaForge/games` folder. Rename it accordingly.
- Run the `build-script` again, you will see the name of your project listed in project selection prompt with an index number. Enter `g(index number)` to load your new project.

## Viewport Navigation and Hotkeys 

PandaForge provides two viewport panels:

- **GameView** — the player camera's view; a preview of the final game.
- **SceneView** — the developer's view of the scene, used when building
  scenes and game mechanics.

**SceneCamera Controls:**
| Action | Input |
|--------|-------|
| Pan    | Hold `Alt` + `Middle Mouse Button` drag |
| Rotate | Hold `Alt` + `Left Mouse Button` drag |
| Zoom   | Hold `Alt` + `Right Mouse Button` drag |

**HotKeys:**
| Action | Input |
|--------|-------|
| Toggle Infinite Grid | `Ctrl-g` |
| Reset SceneCamera | `Ctrl-r` |
| Increase GameView Size | `Ctrl-i` |
| Decrease GameView Size | `Ctrl-d` |

</br>

| GameView Settings | |
|---|---|
| Reposition | `Ctrl` + `1` → bottom-left, `2` → bottom-right, `3` → top-left, `4` → top-right |
| Center | `Ctrl` + `Numpad 0` centers GameView on screen |

## Scripting 
`game.py` located in project directory is your game code entry point. It must contain a class name `MyGame`.
- `MyGame` takes `MyApp` dataclass as constructor param.</br> `MyApp` contain references to Panda3D and PandaForge systems.
- Communication between PandaForge and your game code is handled through events.

A simple game-script example.

```
import panda3d.core as p3d
from forge import EVENT_BUS
from forge import ForgeUtils


class MyGame:
    def __init__(self, app):
        self._app = app  # showbase
        self._render = app.game_render()
        self._player_cam = app.player_cam()

        # create a update task
        ForgeUtils.create_task(self.on_update, "game-update")

    def on_update(self, task):
        return task.cont

    @EVENT_BUS.on("on_win_event")
    def on_win_event(self, win, aspect_ratio):
        print(f"[window_event] win: {win} aspect_ratio: {aspect_ratio}")

    @EVENT_BUS.on("on_event")
    def on_event(self, evt, down=False, up=False, repeat=False):
        print(f"event-name: {evt} isdown: {down} isup: {up} isrepeat: {repeat}")
```
