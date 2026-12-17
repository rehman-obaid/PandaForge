from dataclasses import dataclass
from panda3d.core import WindowProperties
from .forge_utils import ForgeUtils


@dataclass
class MouseData:
    _mouse_x = 0.0
    _mouse_y = 0.0
    _has_mouse = False
    _relative_mode = False
    _mouse_mode = WindowProperties.M_absolute
    
    def update(self, has_mouse, mouse_x, mouse_y):
        self._has_mouse = has_mouse

        if self._has_mouse:
            self._mouse_x = mouse_x
            self._mouse_y = mouse_y
        else:
            self._mouse_x = 0
            self._mouse_y = 0
        
    def set_mouse_mode(self, mode):
        self._mouse_mode = mode
        
    def toggle_relative_mouse(self):
        self._relative_mode = not self._relative_mode
        return self._relative_mode

    def is_relative_mode(self):
        return self._relative_mode == True

    def get_mode(self): return self._mouse_mode
    def get_mouse_x(self): return self._mouse_x
    def get_mouse_y(self): return self._mouse_y
    def has_mouse(self): return self._has_mouse


@dataclass
class Mouse:
    _dr = None  # display region
    
    _mx = 0.0
    _my = 0.0

    _dx = 0.0
    _dy = 0.0

    _last_x = 0.0
    _last_y = 0.0

    _zoom = 0

    _horizontal_axis = 0.0
    _vertical_axis = 0.0

    _has_mouse = False
    _last_valid = False
    _is_relative_mode = False
    _ignore_relative_frame = False

    def update(
        self,
        mouse_data
    ):
        self._has_mouse = mouse_data.has_mouse()
        mouse_x = mouse_data.get_mouse_x()
        mouse_y = mouse_data.get_mouse_y()
        is_relative = mouse_data.is_relative_mode()
        
        if self._dr is not None and self._has_mouse:
            if is_relative:
                # in relative mode mouse is forced centered on screen and only
                # the displacement (dx, dy) matters so it makes sense to make it
                # always available to all display regions, unless excplicitly
                # specified otherwise
                self._has_mouse = True
            else:
                self._has_mouse = ForgeUtils.is_mouse_in_display_region(
                    self._dr, mouse_x, mouse_y
                ) and self._has_mouse

        if self._has_mouse:
            if is_relative:
                if not self._is_relative_mode:
                    # Entering relative mode
                    self._is_relative_mode = True
                    self._ignore_relative_frame = True
                    self._dx = 0
                    self._dy = 0
                elif self._ignore_relative_frame:
                    # Discard the first frame after entering relative mode
                    self._dx = 0
                    self._dy = 0
                    self._ignore_relative_frame = False
                else:
                    # Normal relative mouse movement
                    self._dx = mouse_x
                    self._dy = mouse_y
                    
                # MouseWatcher will report 0,0 next frame — but to be safe,
                # treat this frame's post-warp read as the new baseline
                self._last_valid = False
            else:
                if self._is_relative_mode or not self._last_valid:
                    self._dx = 0
                    self._dy = 0
                    
                    self._is_relative_mode = False
                else:
                    self._dx = mouse_x - self._last_x
                    self._dy = mouse_y - self._last_y

                self._last_x = mouse_x
                self._last_y = mouse_y
                
                self._last_valid = True
                
            self._mx = mouse_x
            self._my = mouse_y
       
        else:
            self._dx = 0
            self._dy = 0

        self._horizontal_axis = 1 if self._dx > 0 else (-1 if self._dx < 0 else 0)
        self._vertical_axis = 1 if self._dy > 0 else (-1 if self._dy < 0 else 0)

    def set_display_region(self, dr): self._dr = dr
    def clear_display_region(self): self._dr = None

    def display_region(self): return self._dr
    def mouse_x(self): return self._mx
    def mouse_y(self): return self._my
    def dx(self): return self._dx
    def dy(self): return self._dy
    def zoom(self): return self._zoom
    def horizontal_axis(self): return self._horizontal_axis
    def vertical_axis(self): return self._vertical_axis
    def has_mouse(self): return self._has_mouse
