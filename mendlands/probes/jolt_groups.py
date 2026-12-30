WORLD = "mendlands.jolt.probe"
SHAPE = ("box", .45, .45, .45)
PLACES = [(x - 4.5, 2, z - 4.5) for z in range(10) for x in range(10)]
for name in ("bodies", "contact", "ray", "pushed"):
    ui.register("jolt_" + name, "out", kind="number")
ui.register("jolt_command", "in", kind="number")
last = 0
contact = False
pushed = False
mesh = None


def step(io):
    global last, contact, pushed
    if io.physics_world(WORLD, bodies=128):
        io.physics_spawn(WORLD, "floor", ("box", 11, 1, 11),
                         [(0, -.5, 0)], motion="static")
        io.physics_spawn(WORLD, "debris", SHAPE, PLACES)
    command = int(io.read("jolt_command") or 0)
    body = io.physics_body(WORLD, "debris", 0)
    if command > last:
        last = command
        if command == 1 and body:
            io.physics_push(WORLD, "debris", impulse=(0, 150, 0), index=0)
        elif command == 2:
            io.physics_remove(WORLD, "debris")
        elif command == 3:
            io.physics_spawn(WORLD, "debris", SHAPE, PLACES)
            contact = False
    if command == 1 and body and body["at"][1] > .4:
        pushed = True
    contact = contact or any(
        {event["a"][0], event["b"][0]} == {"floor", "debris"}
        for event in io.physics_contacts(WORLD)
    )
    ray = io.physics_ray(WORLD, (-4.5, 6, -4.5), (0, -1, 0))
    io.write("jolt_ray", int(ray is not None and ray["body"][0] == "debris"))
    io.write("jolt_contact", int(contact))
    io.write("jolt_pushed", int(pushed))
    io.write("jolt_bodies", io.physics_stats(WORLD)["bodies"])


def draw(ui):
    global mesh
    if mesh is None:
        mesh = ui.mesh_shape(*SHAPE)
    ui.scene3d([{"mesh": mesh, "bodies": WORLD + "/debris", "color": "#D6A75A"}],
               eye=(0, 14, -11), target=(0, 0, 0), height=440)
