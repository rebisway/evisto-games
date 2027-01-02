"""Writes probes/scenario.txt: scenario 1 played in the engine, every command aimed at. From games\brassway:
    python probes/make_scenario.py"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
out = ["# Written by make_scenario.py. From application\\:\n"
       "#   python tools/bridge.py ../games/brassway/probes/scenario.txt ../games/evo/brassway.evo --timeout 1500\n",
       (HERE / "mission01.txt").read_text(encoding="utf-8").split("\n", 2)[2]]


def add(*lines):
    out.extend(line + "\n" for line in lines)


def key(letter, after=8):
    add(f"holdkeys {letter}", "wait 4", "holdkeys", f"wait {after}")


def use(target, letter="e", after=8):
    add(f"set test.s1.aim {target}", "wait 15", "expect test.game.target " + {"chock": "chock"}.get(target, target))
    key(letter, after)


def push(goal):
    add(f"set test.s1.push {goal}", "wait 5", "holdkeys e", "waitfor test.s1.pushed true 2400", "holdkeys", "wait 60")


def lift(floor):
    add(f"waitfor test.s1.lift.floor {floor} 900", "wait 20")


def mission(done, following):
    add("wait 10", f"expect test.s1.mission {following}", f"shot {{out}}/m{done}.png")


def dial(lock, *notches):
    for drum, count in enumerate(notches):
        for _ in range(count):
            use(f"drum_{lock}_{drum}")


add("shot {out}/locked.png")
dial("lever", 2, 2, 2)
add("wait 10", "expect test.s1.mission 01_02", "shot {out}/unlocked.png")
use("brake")
use("lever")
push("factory")
push("start")
use("lever")
push("north")
dial("stop", 1, 2)
mission("02", "01_03")
dial("joint", 1, 2)
push("aboard")
push("off_low")
mission("03", "01_04")
dial("winch", 1, 1, 1)
for _ in range(3):
    use("winch")
use("boiler")
key("r")
add("waitfor test.s1.steam.running true 900")
use("lock")
use("up", after=40)
mission("04", "01_05")
use("up")
add("expect test.s1.lift.state stopped")
use("winch")
use("boiler")
use("up")
lift("high")
use("lock")
mission("05", "01_06")
use("call_low")
lift("low")
use("lock")
push("aboard")
use("brake")
use("chock")
add("expect test.s1.chocked true")
use("boiler")
use("lock")
use("up")
mission("06", "01_07")
lift("high")
use("call_low")
lift("low")
use("lock")
use("chock")
use("brake")
push("stand")
use("nacelle", after=60)
add("expect test.s1.nacelle wagon")
use("nacelle", "r")
use("boiler")
push("aboard")
use("brake")
use("chock")
use("step", after=90)
add("expect test.game.player.seat seat")
key("f")
lift("high")
key("f")
mission("07", "01_08")
add('set test.game.player.look "90 -10"', "wait 10")
key("e", 60)
add('expect test.game.player.seat ""')
use("chock")
use("brake")
push("off_high")
use("nacelle", "r")
use("nacelle", after=60)
add("expect test.s1.nacelle hangar")
use("boiler")
push("back_aboard")
use("brake")
use("chock")
use("lock")
use("down")
lift("low")
use("lock")
use("chock")
use("brake")
push("off_low")
mission("08", "01_09")


def cart(goal, yaw):
    add("set test.s1.aim cart", "wait 15", "expect test.game.target cart", "holdkeys e", "wait 8",
        f"set test.s1.push {goal}", f'set test.game.player.look "{yaw} -35"',
        "waitfor test.s1.pushed true 2400", "holdkeys", "wait 40")


use("cart", "r")
cart("cart_buffer", -6)
use("cart", "f")
mission("09", "01_10")
push("moving")
use("cart", "r")
use("cart", "f")
cart("cart_away", 180)
add("wait 20", "shot {out}/m10.png", "channels {out}/end.csv test")
(HERE / "scenario.txt").write_text("".join(out), encoding="utf-8", newline="\n")
