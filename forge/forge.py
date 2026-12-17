import panda3d.core as p3d
from direct.showbase.ShowBase import ShowBase
from .mouse import MouseData, Mouse
from .forge_utils import ForgeUtils
from .scene_cam import SceneCamera
from .geom_utils import GeomUtils
from .game_view import (
    GameViewStyle,
    GameViewSettings,
    GAME_VIEW_DEFAULT_SIZE
)

from .event import Observable


EDITOR_MASK = p3d.BitMask32.bit(0)
GAME_MASK = p3d.BitMask32.bit(1)
EVENT_BUS = Observable()


# PandaForge
class Forge(ShowBase):
    def __init__(self, game, ed_res_path, game_res_path):
        ShowBase.__init__(self)
        self.disableMouse()
        
        # add game resources search path to Panda3D's
        # models search path, otherwise Panda3D won't
        # be load resources from game resources path
        model_path = p3d.getModelPath()
        model_path.prependDirectory(ed_res_path)
        model_path.prependDirectory(game_res_path)
        
        # =========== event handling ===========
        # event handling
        self.buttonThrowers[0].node().setButtonDownEvent("btn_down")
        self.buttonThrowers[0].node().setButtonRepeatEvent("btn_repeat")
        self.buttonThrowers[0].node().setButtonUpEvent("btn_up")
        
        self.accept("window-event", self._on_win_evt)
        self.accept("btn_down", self._on_button_down)
        self.accept("btn_repeat", self._on_button_repeat)
        self.accept("btn_up", self._on_button_up)

        # =========== editor view rendering ===========
        # pixel2d
        # This special root, pixel2d, uses units in pixels that are relative
        # to the window. The upperleft corner of the window is (0, 0),
        # the lowerleft corner is (xsize, -ysize), in this coordinate system.
        self._pixel2d = self.render2d.attach_new_node("Pixel2D")
        self._pixel2d.set_pos(-1, 0, 1) 

        # editor display region
        display_region = self.cam.node().getDisplayRegion(0)
        display_region.set_clear_color_active(True)
        display_region.set_clear_color(p3d.LVecBase4(0, 0, 0, 1.0))

        # scene-camera
        cam_np = ForgeUtils.create_cam(
            "SceneCam",
            ForgeUtils.create_prespective_lens(),
            self.render,
            display_region
        )
        
        self._scene_cam = SceneCamera(cam_np)
        
        # infinite grid
        self._grid_np = GeomUtils.create_square()
        self._grid_np.reparent_to(self._scene_cam.np)
        self._grid_np.set_transparency(p3d.TransparencyAttrib.M_alpha)

        grid_shader = p3d.Shader.load(p3d.Shader.SL_GLSL,
            "shaders/grid.vert", "shaders/grid.frag"
        )

        self._grid_np.set_two_sided(True)
        self._grid_np.set_shader(grid_shader)
        self._grid_np.set_shader_input("camPos", self._scene_cam.np.get_pos())
        self._grid_np.set_shader_input("majorScale", 1)
        self._grid_np.set_shader_input("minorScale", 10)
 
        # init direction reference axis
        self._view_axes = GeomUtils.create_3lines_axes(1, 1)
        self._view_axes.set_scale(25)
        self._view_axes.reparent_to(self._pixel2d)
        
        # =========== gameview rendering ===========
        # create a top level scene node.
        # all scene-nodes should be parented to this
        self._gameview_settings = GameViewSettings()
        
        self._scene_np = p3d.NodePath("SceneNP")
        self._scene_np.reparent_to(self.render)

        self._game_dr = ForgeUtils.create_dr(
            self.win,
            p3d.LColor(0.2, 0.2, 0.2, 1.0),
            p3d.LVecBase4f(0, 0.3, 0, 0.3)
        )
        
        self._player_cam = ForgeUtils.create_cam(
            "SceneCam",
            ForgeUtils.create_prespective_lens(),
            self._scene_np,
            self._game_dr
        )
        
        self._scene_cam.np.node().set_camera_mask(EDITOR_MASK)
        self._player_cam.node().set_camera_mask(GAME_MASK)

        self._game_mouse_watcher = p3d.MouseWatcher()
        self._game_mouse_watcher.setDisplayRegion(self._game_dr)

        base.mouseWatcher.getParent().attachNewNode(self._game_mouse_watcher)
        
        # =========== init other classes ===========
        self._mouse = Mouse()
        self._mouse_data = MouseData()
        self._game = game(self)

        # =========== tasks and updates ===========
        ForgeUtils.create_task(self._on_update, "forge-update")
        
        # =========== scene debug info ===========
        self._last_scene_np_children = -1
        self._create_scene_info()
        self._num_lights = 0
        self._num_nps = 0
        
        # =========== set default values ===========
        # set Panda3d mouse mode to "absolute", relative and confined modes
        # are handled manually
        ForgeUtils.set_mouse_mode(self.win, p3d.WindowProperties.M_absolute)
        self._mouse_data.set_mouse_mode(p3d.WindowProperties.M_absolute)
        
        # register a cleanup function
        self.finalExitCallbacks.append(self.cleanup)

    def _create_scene_info(self):
        # Create TextNode
        self._text_node = p3d.TextNode('debug_info')
        self._text_node.set_text("PandaForge | 0 Lights | 0 NodePaths | 0 FPS")
        self._text_node.set_align(p3d.TextNode.ALeft)
        
        self._text_np = self.aspect2d.attach_new_node(self._text_node)
        self._text_np.set_scale(0.05)

    def _update_scene_info(self, scene_state_changed=False):
        # current FPS: get from global clock
        fps = globalClock.get_average_frame_rate()
        
        if scene_state_changed:
            # count num NodePaths
            num_lights, num_cams, num_nps = ForgeUtils.count_nodepaths(self._scene_np)

            # --- Format and update text ---
            info = f"PandaForge | {num_lights} Lights | {num_nps} NodePaths | {fps:.1f} FPS"
            self._text_node.set_text(info)
            
            self._num_lights = num_lights
            self._num_nps = num_nps
        else:
            # --- Format and update text ---
            info = f"PandaForge | {self._num_lights} Lights | {self._num_nps} NodePaths | {fps:.1f} FPS"
            self._text_node.set_text(info)

    def _on_button_down(self, evt):
        if evt == "control-c":
            props = p3d.WindowProperties()
            
            if self._mouse_data.toggle_relative_mouse():
                props.set_cursor_hidden(True)
            else:
                props.set_cursor_hidden(False)
        
            self.win.request_properties(props)
   
        elif evt == "control-i":
            self.increase_gameview_size()
        elif evt == "control-d":
            self.decrease_game_view_size()
        elif evt == "control-r":
            self._scene_cam.reset()
        elif evt == "control-g":
            if self._grid_np.is_hidden(): self._grid_np.show()
            else: self._grid_np.hide()

        # change gameview style
        if evt == "control-1": self.set_gameview_style(GameViewStyle.BOTTOM_LEFT)
        elif evt == "control-2": self.set_gameview_style(GameViewStyle.BOTTOM_RIGHT)
        elif evt == "control-3": self.set_gameview_style(GameViewStyle.TOP_LEFT)
        elif evt == "control-4": self.set_gameview_style(GameViewStyle.TOP_RIGHT)
        elif evt == "control-0": self.set_gameview_style(GameViewStyle.CENTER)

        # send event to game
        EVENT_BUS.trigger("on_event", self._game, evt, True, False, False)

    def _on_button_repeat(self, evt):
        # print(f"Pressed: {evt}-repeat")
        EVENT_BUS.trigger("on_event", self._game, evt, True, False, True)

    def _on_button_up(self, evt):
        # print(f"Pressed: {evt}-up")
        EVENT_BUS.trigger("on_event", self._game, evt, False, True, False)

    def _on_win_evt(self, win):
        self.windowEvent(win)  # defined in showbase
        
        if win == None or win != self.win or win.is_closed():
            return

        aspect_ratio = self.getAspectRatio(win)

        self._pixel2d.set_scale(2.0 / win.get_x_size(), 1.0, 2.0 / win.get_y_size())

        self._scene_cam.on_win_event(aspect_ratio)
        self._view_axes.set_pos(win.get_x_size() - 50, 0, -50)
        self._text_np.set_pos(-aspect_ratio+0.015, 0, 0.945)  # top-left corner
        self._player_cam.node().get_lens().set_aspect_ratio(aspect_ratio)
        EVENT_BUS.trigger("on_win_event", self._game, win, aspect_ratio)
        
    def _on_update(self, task):
        # update mouse data
        if self.mouseWatcherNode.has_mouse():
            if self._mouse_data.is_relative_mode():
                self.win.move_pointer(
                0,
                round(self.win.get_x_size() / 2),
                round(self.win.get_y_size() / 2)
            )
            
            self._mouse_data.update(
                True,
                self.mouseWatcherNode.get_mouse_x(),
                self.mouseWatcherNode.get_mouse_y()
            )
        else:
            self._mouse_data.update(False, 0, 0)
        
        # update mouse
        if self._mouse_data.has_mouse():            
            self._mouse.update(self._mouse_data)
        else:
            self._mouse.update(self._mouse_data)

        # update camera
        self._scene_cam.update(
            self._mouse.dx(),
            self._mouse.dy(),
            self.is_btn_down("alt"),
            self.is_btn_down("control"),
            self.is_btn_down(p3d.MouseButton.one().get_index()),
            self.is_btn_down(p3d.MouseButton.two().get_index()),
            self.is_btn_down(p3d.MouseButton.three().get_index())
        )
        
        # update direction reference axis
        camera_quat = self._scene_cam.np.get_quat()
        camera_quat.invert_in_place()
        self._view_axes.set_quat(camera_quat)
        
        # update direction reference axis
        self._grid_np.set_shader_input("camPos", self._scene_cam.np.get_pos())
        
        # update scene info
        if self._scene_np.get_num_children() != self._last_scene_np_children:
            self._last_scene_np_children = self._scene_np.get_num_children()
            self._update_scene_info(scene_state_changed=True)
        else:
            self._update_scene_info(scene_state_changed=False)
            
        # continue
        return task.cont

    def cleanup(self):
        task_mgr = p3d.AsyncTaskManager.get_global_ptr()
        for task in task_mgr.get_tasks():
            if len(task.name) > 11 and task.name[:11] == "PandaForge_":
                task_mgr.remove(task)

        # for task in task_mgr.get_tasks():
            # print(f"{task.name}: sort={task.getSort()}, priority={task.getPriority()}")

    def increase_gameview_size(self):
        increment = (1.0 - GAME_VIEW_DEFAULT_SIZE) / 4.0
        min_size = GAME_VIEW_DEFAULT_SIZE
        
        self._gameview_settings.size = clamp(
            self._gameview_settings.size + increment, min_size, 1.0
        )
        
        self.update_game_view(self._gameview_settings, self._game_dr)

    def decrease_game_view_size(self):
        decrement = (1.0 - GAME_VIEW_DEFAULT_SIZE) / 4.0
        min_size = GAME_VIEW_DEFAULT_SIZE
        
        self._gameview_settings.size = clamp(
            self._gameview_settings.size - decrement, min_size, 1.0
        )
 
        self.update_game_view(self._gameview_settings, self._game_dr)

    def update_game_view(self, gameview_settings, dr3d):
        width = gameview_settings.size
        height = gameview_settings.size
        style = gameview_settings.style
        
        left_anchor = (style == GameViewStyle.BOTTOM_LEFT or style == GameViewStyle.TOP_LEFT)
        right_anchor = (style == GameViewStyle.BOTTOM_RIGHT or style == GameViewStyle.TOP_RIGHT)
        bottom_anchor = (style == GameViewStyle.BOTTOM_LEFT or style == GameViewStyle.BOTTOM_RIGHT)
        top_anchor = (style == GameViewStyle.TOP_LEFT or style == GameViewStyle.TOP_RIGHT)
        center = (style == GameViewStyle.CENTER)

        if center:
            left = 0.5 - width / 2.0
            right = 0.5 + width / 2.0
            bottom = 0.5 - height / 2.0
            top = 0.5 + height / 2.0
        else:
            left = 0.0 if left_anchor else 1.0 - width
            right = width if left_anchor else 1.0
            
            bottom = 0.0 if bottom_anchor else 1.0 - height
            top = height if bottom_anchor else 1.0

        # Update 3d and 2d display-regions
        dr3d.set_dimensions(left, right, bottom, top)
 
    def set_gameview_style(self, style: GameViewStyle):
        self._gameview_settings.style = style
        self.update_game_view(self._gameview_settings, self._game_dr)

    def is_btn_down(self, btn):
        return self.mouseWatcherNode.is_button_down(btn)

    def mouse_data(self): return self._mouse_data
    def game_dr(self): return self._game_dr
    def game_render(self): return self._scene_np
    def player_cam(self): return self._player_cam
