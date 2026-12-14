# build.py
import os
import sys
import importlib.util
from forge.utils import to_unix_path
from forge import Forge


ROOT_DIR = os.getcwd()
DEMO_PROJECTS_DIR = os.path.join(ROOT_DIR, "demos")
USER_PROJECTS_DIR = os.path.join(ROOT_DIR, "games")

DEMO_PROJECTS = {}
USERS_PROJECTS = {}
PROJECT_NAME = None
PROJECT_PATH = None

# Ensure necessary directories exist
for d in [DEMO_PROJECTS_DIR, USER_PROJECTS_DIR]:
    try:
        os.makedirs(d, exist_ok=True)
    except:
        debug_out("\n[!] FATAL ERROR: Unable to create required directories")
        debug_out(traceback.format_exc())
        sys.exit()


def __log(*args, **kwargs):
    """ Prints a debug output string """
    
    print(*args, file=kwargs.pop("file", None))

def __debug_err(*args, exit=True, prefix="Error: "):
    """ Prints a error output string """
    
    __log(prefix + "".join(map(str, args)))
    if exit:
        __log("Exiting PandaForge...\n")
        sys.exit(1)

def build_projects_info():
    annotations = {
        "games": "# Main directory for user-defined projects",
        "demos"   : "# Directory for demo projects"
    }
    
    demos_cout = 1
    game_cout = 1
    
    __log("src")
    for top_level_dir in ["games", "demos"]:
        dir_path = os.path.join(ROOT_DIR, top_level_dir)
        if os.path.isdir(dir_path):
            parent_dir_name = os.path.basename(dir_path)
            __log(f"├── {top_level_dir} {annotations.get(top_level_dir, '')}")
        
            excluded = {"__pycache__"}
            with os.scandir(dir_path) as entries:
                subdirs = [
                    entry for entry in entries
                    if entry.is_dir() and entry.name not in excluded
                ]

            for i, sub_dir in enumerate(subdirs, 1):
                if parent_dir_name == "demos":
                    DEMO_PROJECTS[demos_cout] = sub_dir.name
                    demos_cout += 1
                if parent_dir_name == "games":
                    USERS_PROJECTS[game_cout] = sub_dir.name
                    game_cout += 1
                prefix = "└──" if i == len(subdirs) else "├──"
                __log(f"│   {prefix} {i}. {sub_dir.name}")

            __log("│")
    __log("")

def get_user_project():
    global PROJECT_NAME, PROJECT_PATH
    
    PROJECT_NAME = PROJECT_PATH = None
    
    _break_outer_loop = False
    
    while True:
        if _break_outer_loop:
            break
    
        project_name = input("Enter project index or -1 to exit: ").strip()

        if not project_name:
            __log("Project index cannot be empty. Please try again.\n")
            continue
        elif project_name == "-1":
            __log("Exiting PandaForge...\n")
            sys.exit(1)
            
        prefix = project_name[0]

        if prefix.lower() != "g" and prefix.lower() != "d":
            __log(f"Invalid prefix: {prefix.lower()}\n")
            continue

        index = int(project_name[1:])
        game_path = demo_path = None
        
        if prefix.lower() == 'g' and index in USERS_PROJECTS:
            project_name = USERS_PROJECTS[index]
            game_path = os.path.join(USER_PROJECTS_DIR, project_name)
        elif prefix.lower() == 'd' and index in DEMO_PROJECTS:
            project_name = DEMO_PROJECTS[index]
            demo_path = os.path.join(DEMO_PROJECTS_DIR, project_name)
        else:
            __log(f"Invalid entry: No project found at {project_name}\n")
            continue
        
        if game_path and os.path.exists(game_path):
            PROJECT_PATH = game_path
            PROJECT_NAME = project_name
            break
        elif demo_path and os.path.exists(demo_path):
            PROJECT_PATH = demo_path
            PROJECT_NAME = project_name
            break
        else:
            __log(f"Unable to find project\n")
            break

def import_game(game_path):
    """Import the Game class from the given project path."""
    game_file = os.path.join(game_path, "game.py")

    if not os.path.isfile(game_file):
        __debug_err("Game script does not exist!")

    try:
        # Use the project path so relative imports inside game.py resolve correctly
        spec = importlib.util.spec_from_file_location("game", game_file)
        if spec is None or spec.loader is None:
            __debug_err(f"Could not create module spec for: {game_file}")

        module = importlib.util.module_from_spec(spec)
        # Register in sys.modules so dataclasses/pickle/relative imports work
        sys.modules["game"] = module
        sys.path.insert(0, game_path)
        spec.loader.exec_module(module)
    except Exception as e:
        __debug_err(f"Failed to import Game from '{game_file}'", exit=False)
        __debug_err(e, prefix="    Messsage: ")

    if not hasattr(module, "MyGame"):
        __debug_err(f"'{game_file}' does not define a 'MyGame' class.")

    return module.MyGame  # return the class, not the module


if __name__ == "__main__":
    print("\nPandaForge Project Configuration")
    
    build_projects_info()
    get_user_project()
    
    __log(f"Starting Project: {PROJECT_NAME}")
    
    ed_res_path = to_unix_path(os.getcwd(), "forge", "resources")
    project_path = to_unix_path(PROJECT_PATH)
    project_res_path = to_unix_path(PROJECT_PATH, "resources")
    
    print(f"\nPandaForge Started...")
    print(f"    Project Path: {project_path}")
    print(f"    Project Resources Path: {project_res_path}\n")

    game = import_game(PROJECT_PATH)
    forge = Forge(game, ed_res_path, project_res_path)
    forge.run()
