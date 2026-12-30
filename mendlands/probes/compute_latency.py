"""Vérifie un readback identifié et le repli CPU, sur une copie de test."""
for name in ("request", "force_cpu"):
    ui.register(name, "in", kind="number")
for name in ("ack", "total", "delay", "cpu", "isolated", "draw_ack", "count"):
    ui.register(name, "out", kind="number")

BUFFER = "mendlands.probe.latency"
SHADER = """
void compute(uint i)
{
    float seq = param[0].w;
    buffer0[i] = vec4(seq * 10.0 + float(i), seq, 0.0, 0.0);
}
"""
draw_marker = False
seq = 0
age = 0
pending = False
count = 0


def step(io):
    global seq, age, pending, count
    io.write("isolated", int(not draw_marker))
    if not pending:
        request = int(io.read("request") or 0)
        if request <= seq:
            return
        seq, age, pending = request, 0, True
        count += 1
        force_cpu = bool(io.read("force_cpu"))
        if not force_cpu:
            io.gpu_buffer(BUFFER, 4, vectors=1)
        else:
            finish(io, sum(seq * 10 + i for i in range(4)), True)
            return
    else:
        age += 1
    values = io.gpu_read(BUFFER)
    if values is not None and len(values) == 16 and all(values[i] == seq for i in (1, 5, 9, 13)):
        finish(io, sum(values[::4]), False)
    elif age >= 60:
        finish(io, sum(seq * 10 + i for i in range(4)), True)
    else:
        io.gpu_compute(SHADER, [BUFFER], 4, params=(seq,))


def finish(io, total, cpu):
    global pending
    io.write("total", total)
    io.write("delay", age)
    io.write("cpu", int(cpu))
    io.write("count", count)
    io.write("ack", seq)
    pending = False


def draw(ui):
    global draw_marker
    draw_marker = True
    ui.shared["draw_ack"] = ui.shared.get("ack", 0)
