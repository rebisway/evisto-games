# Evisto games

*Version française : [README.fr.md](README.fr.md).*

Games made with [Evisto](https://github.com/rebisway/evisto), written in Python and drawn by the graphics card.

| Game | | State |
| --- | --- | --- |
| [Wildlands 2](#wildlands-2) | Exploration and building in a world of blocks | **Available** |
| [Mendlands](#mendlands) | Bringing a ruined land back to life | In progress |

## Wildlands 2

![The six worlds of Wildlands 2](wildlands-2/assets/images/banner.png)

**Available: [download wildlands-2.evo](https://github.com/rebisway/evisto-games/raw/main/evo/wildlands-2.evo)**

Six worlds once shared a single Heart. It broke in one night, and each world fell in its own way. Explore them, gather, craft, build and repair: every world has its own story in ten missions, and changes as you bring it back to life.

| World | |
| --- | --- |
| 1. The Builders' Legacy | Wake a silent valley and learn why its people left. |
| 2. The Dead Planet | Stranded on a dead planet, make its air fit to breathe. |
| 3. The Ten Elemental Realms | Gather nine essences to mend the Heart of a broken world. |
| 4. The Drowned Lands | Sail between the islands and look for the lands under the sea. |
| 5. The Mechanical World | Bring rusted mills, engines and railways back to life. |
| 6. The Last Lighthouse | Relight the beacons and bring back a long forgotten Sun. |

| The Dead Planet | The Drowned Lands |
| --- | --- |
| ![Wreck of a ship among red cliffs](docs/images/wildlands-2-dead-planet.jpg) | ![Islands and a tower in the sea](docs/images/wildlands-2-drowned-lands.jpg) |
| **The Mechanical World** | **The Last Lighthouse** |
| ![Water wheel and stone ring](docs/images/wildlands-2-mechanical-world.jpg) | ![Lit house in the night](docs/images/wildlands-2-last-lighthouse.jpg) |

There is also a short tutorial and a free mode, where you build what you like. The game speaks seven languages, and lets you choose how much it guides you.

| Keys | |
| --- | --- |
| WASD or ZQSD | move (Shift runs, Space jumps) |
| Click in the picture | look with the mouse (Esc releases it) |
| F, E or left click | interact |
| I, K, O | inventory, workshop, map |
| L | a clue, then the place, then the solution |
| V, M | save, menu |
| H | every command |

## Mendlands

![Mendlands: Restore the land. Rebuild life.](mendlands/assets/title.jpg)

**In progress: not ready to download yet.**

*Restore the land. Rebuild life.* An old quarry, a bare desert, rubbish at the bottom of the pits, and three people with a few tools. Clear, sort, repair, find water, plant: the land answers. Grass, trees and animals come back where the ground and the water are healthy again, and new inhabitants settle.

There is no fighting and no enemy. You give the orders from above, and you can come down at any time to walk around on foot.

| At the start | The camp |
| --- | --- |
| ![An abandoned truck in the quarry](docs/images/mendlands-quarry.jpg) | ![Cabins, inhabitants and the first plot](docs/images/mendlands-camp.jpg) |
| **The pond** | **The pens** |
| ![Trees around clear water](docs/images/mendlands-pond.jpg) | ![Birds raised among the lavender](docs/images/mendlands-pens.jpg) |

The first territory, with its ten missions, can already be played from start to finish; it is now being balanced and extended. The game is in English and French, and needs Vulkan.

## Play

1. Install [Evisto](https://github.com/rebisway/evisto/releases) 2.8.0 or later.
2. Download the `.evo` file of the game and open it with a double click.
3. Allow its scripts when Evisto asks: the whole game is written in them.

To pack the games from their sources: `.\pack.ps1 wildlands-2` on Windows, `./pack.sh wildlands-2` on Linux.

## License

[GNU Affero General Public License 3.0](LICENSE).
