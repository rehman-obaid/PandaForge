import panda3d.core as p3d


class ForgeUtils:
    def create_task(callback, task_name, sort=-1, priority=-1):
        task_func = p3d.PythonTask(callback)
        task_func.set_sort(sort)
        task_func.set_priority(priority)
        task_func.set_name(f"PandaForge_{task_name}")
        task_mgr = p3d.AsyncTaskManager.get_global_ptr()
        task_mgr.add(task_func)
        return task_func

    def is_mouse_in_display_region(display_region, mouse_x, mouse_y):
        """
        Check if the mouse is within the given DisplayRegion.
        
        :param display_region: a Panda3D DisplayRegion object
        :param mouse_x: base.mouseWatcherNode.get_mouse_x() -- in [-1, 1]
        :param mouse_y: base.mouseWatcherNode.get_mouse_y() -- in [-1, 1]
        :return: True if the mouse is inside the display region's rectangle.
        """
        # Remap mouse coords from [-1, 1] to [0, 1]
        mx = (mouse_x + 1.0) * 0.5
        my = (mouse_y + 1.0) * 0.5

        # DisplayRegion dimensions are in [0, 1] screen-space
        left, right, bottom, top = display_region.get_dimensions()

        return left <= mx <= right and bottom <= my <= top

    def get_mouse_in_display_region(display_region, mouse_x, mouse_y, coord_space=0):
        """
        Map mouse coordinates into the local space of a DisplayRegion.

        :param display_region: a Panda3D DisplayRegion object
        :param mouse_x: base.mouseWatcherNode.get_mouse_x() -- in [-1, 1]
        :param mouse_y: base.mouseWatcherNode.get_mouse_y() -- in [-1, 1]
        :param coord_space:
            0 -> return normalized [0, 1] coords (normal)
            1 -> return normalized [-1, 1] coords (signed)
            2 -> return pixel coords relative to the region [0, w_px) x [0, h_px) (pixels)
        :return: (x, y) in the requested space (may be outside the nominal range
            if the mouse is outside the region), or None on invalid input.
        """
        if coord_space not in (0, 1, 2):
            raise ValueError("coord_space must be 0, 1, or 2")

        # Remap mouse coords from [-1, 1] to [0, 1] screen space
        mx = (mouse_x + 1.0) * 0.5
        my = (mouse_y + 1.0) * 0.5

        left, right, bottom, top = display_region.get_dimensions()

        width = right - left
        height = top - bottom
        if width <= 0.0 or height <= 0.0:
            return None

        # Normalized [0, 1] local coords
        local_x = (mx - left) / width
        local_y = (my - bottom) / height

        if coord_space == 0:
            return local_x, local_y

        if coord_space == 1:
            # [0, 1] -> [-1, 1]
            return local_x * 2.0 - 1.0, local_y * 2.0 - 1.0

        # coord_space == 2: pixels
        px = local_x * display_region.get_pixel_width()
        py = local_y * display_region.get_pixel_height()
        return px, py

    def constraint_mouse(display_region, mouse_mode):
        pass

    def create_cam(name, lens, render, dr):
        cam = p3d.Camera(name)
        cam.set_lens(lens)
        cam_np = p3d.NodePath(cam)
        
        if render is not None: cam_np.reparent_to(render)
        if dr is not None: dr.set_camera(cam_np)
        
        return cam_np

    def create_prespective_lens(near=0.05, far=1000, fov=60):
        lens = p3d.PerspectiveLens()
        lens.set_fov(fov)
        lens.set_near_far(near, far)
        return lens

    def create_ortho_lens(nnear=0.05, far=1000, film_size=p3d.LVecBase2i(2, 2)):
        lens = p3d.OrthographicLens()
        lens.set_film_size(film_size)
        lens.set_near_far(near, far)
        return lens

    def create_dr(win, clear_color: p3d.LColor, size: p3d.LVecBase4f, cam=None):
        dr = win.make_display_region(size)
        dr.set_clear_color_active(True)
        dr.set_clear_depth_active(True)
        dr.set_clear_color(clear_color)
        if cam: dr.set_camera(cam)
        return dr

    def set_mouse_mode(win, requested_mouse_mode):
        wp = p3d.WindowProperties()
        mouse_mode = None

        if (requested_mouse_mode == p3d.WindowProperties.M_absolute or
            requested_mouse_mode == p3d.WindowProperties.M_relative or
            requested_mouse_mode == p3d.WindowProperties.M_confined):

            wp.set_mouse_mode(requested_mouse_mode)
            mouse_mode = requested_mouse_mode
        else:
            print(f"Unable to set_mouse_mode: {requested_mouse_mode} not found.")

            wp.set_mouse_mode(p3d.WindowProperties.M_absolute)
            mouse_mode = p3d.WindowProperties.M_absolute

        win.request_properties(wp)
        return mouse_mode

    def count_nodepaths(nodepath, include_root=False):
        """Recursively counts lights, cameras, and other NodePaths under `nodepath`.

        Returns:
            tuple[int, int, int]: (num_lights, num_cameras, num_other_nodepaths)
        """
        lights, cameras, others = 0, 0, 0

        if include_root:
            node = nodepath.node()
            if node.is_of_type(p3d.LightNode.get_class_type()):
                lights = 1
            elif node.is_of_type(p3d.Camera.get_class_type()):
                cameras = 1
            else:
                others = 1

        for child in nodepath.get_children():
            c_lights, c_cameras, c_others = ForgeUtils.count_nodepaths(child, include_root=True)
            lights += c_lights
            cameras += c_cameras
            others += c_others

        return lights, cameras, others
