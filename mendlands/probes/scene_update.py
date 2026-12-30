"""Probe isolé : mesh persistant, mise à jour et caméra contrôlée."""
from array import array

for name in ("mendlands_scene_ready", "mendlands_scene_updated", "mendlands_camera_x", "mendlands_mouse_unavailable", "mendlands_scene_hit"):
    ui.register(name, "out", kind="number")

mesh = None
instances_mesh = None
frames = 0
updated = False
camera_x = 0
mouse_unavailable = False
scene_hit = False
indices = array("I", [0, 2, 1, 0, 3, 2])
instances = array("f", [-1, .3, 0, 1, 0, 0, 0, 1,
                        1, .3, 0, 1, 0, 0, 0, 1])


def vertices(height):
    return array("f", [v for x, z in ((-3, -3), (3, -3), (3, 3), (-3, 3))
                       for v in (x, height, z, 0, 1, 0, 0, 0)])


def draw(ui):
    global mesh, instances_mesh, frames, updated, camera_x, mouse_unavailable, scene_hit
    if mesh is None:
        mesh = ui.mesh_upload(vertices(0), indices)
        instances_mesh = ui.mesh_shape("box", .6, .6, .6)
    frames += 1
    ui.capture_keys(keys=["right", "u"])
    if ui.key("u") and not updated:
        ui.mesh_update(mesh, vertices(1.0), indices)
        updated = True
    if ui.key("right"):
        camera_x += 1
    hit = ui.scene3d([{"mesh": mesh, "color": "#527A4A"},
                {"mesh": instances_mesh, "transforms": instances, "color": "#D6A75A"}],
               eye=(camera_x, 6, -9), target=(camera_x, 0, 0), background="#1B2430")
    try:
        ui.mouse()
    except ValueError as error:
        mouse_unavailable = "no canvas is open" in str(error)
    scene_hit = scene_hit or hit is not None
    ui.shared["mendlands_scene_ready"] = int(mesh is not None and instances_mesh is not None)
    ui.shared["mendlands_scene_updated"] = int(updated)
    ui.shared["mendlands_camera_x"] = camera_x
    ui.shared["mendlands_mouse_unavailable"] = int(mouse_unavailable)
    ui.shared["mendlands_scene_hit"] = int(scene_hit)
