# Les jeux d’Evisto

*English version: [README.md](README.md).*

Des jeux créés avec [Evisto](https://github.com/rebisway/evisto), écrits en Python et dessinés par la carte graphique.

| Jeu | | État |
| --- | --- | --- |
| [Wildlands 2](#wildlands-2) | Exploration et construction dans un monde de blocs | **Disponible** |
| [Mendlands](#mendlands) | Faire revivre une terre dévastée | En cours |

## Wildlands 2

![Les six mondes de Wildlands 2](wildlands-2/assets/images/banner.png)

**Disponible : [télécharger wildlands-2.evo](https://github.com/rebisway/evisto-games/raw/main/evo/wildlands-2.evo)**

Six mondes partageaient un même Cœur. Il s’est brisé en une nuit, et chacun a sombré à sa façon. Explorez, récoltez, fabriquez, bâtissez, réparez : chaque monde a son histoire en dix missions, et se transforme à mesure que vous le ranimez.

| Monde | |
| --- | --- |
| 1. L’héritage des bâtisseurs | Réveillez une vallée muette et découvrez pourquoi elle fut quittée. |
| 2. La planète morte | Naufragé sur une planète morte, rendez son air respirable. |
| 3. Les dix royaumes élémentaires | Réunissez neuf essences pour réparer le Cœur du monde. |
| 4. Les terres englouties | Naviguez d’île en île et cherchez les terres sous la mer. |
| 5. Le monde mécanique | Remettez en marche moulins, machines et chemins de fer. |
| 6. Le dernier phare | Rallumez les phares et ramenez un Soleil oublié. |

| La planète morte | Les terres englouties |
| --- | --- |
| ![Épave d’un vaisseau entre des falaises rouges](docs/images/wildlands-2-dead-planet.jpg) | ![Des îles et une tour dans la mer](docs/images/wildlands-2-drowned-lands.jpg) |
| **Le monde mécanique** | **Le dernier phare** |
| ![Roue à eau et anneau de pierre](docs/images/wildlands-2-mechanical-world.jpg) | ![Maison éclairée dans la nuit](docs/images/wildlands-2-last-lighthouse.jpg) |

S’y ajoutent un court tutoriel et un mode libre, où l’on bâtit ce que l’on veut. Le jeu parle sept langues, et vous choisissez à quel point il vous guide.

| Touches | |
| --- | --- |
| ZQSD ou WASD | se déplacer (Maj pour courir, Espace pour sauter) |
| Clic dans l’image | regarder à la souris (Échap la libère) |
| F, E ou clic gauche | agir |
| I, K, O | inventaire, atelier, carte |
| L | un indice, puis le lieu, puis la solution |
| V, M | sauvegarder, menu |
| H | toutes les commandes |

## Mendlands

![Mendlands : Restore the land. Rebuild life.](mendlands/assets/title.jpg)

**En cours : pas encore disponible au téléchargement.**

*Réparer la terre. Rebâtir la vie.* Une ancienne carrière, un désert nu, des déchets au fond des fosses, et trois personnes avec quelques outils. Nettoyez, triez, réparez, trouvez l’eau, plantez : la terre répond. L’herbe, les arbres et les animaux reviennent là où le sol et l’eau sont redevenus sains, et de nouveaux habitants s’installent.

Ni combat ni ennemi. Vous donnez les ordres vu du ciel, et vous pouvez à tout moment descendre vous promener à pied.

| Au départ | Le camp |
| --- | --- |
| ![Un camion abandonné dans la carrière](docs/images/mendlands-quarry.jpg) | ![Cabanes, habitants et première parcelle](docs/images/mendlands-camp.jpg) |
| **L’étang** | **Les enclos** |
| ![Des arbres autour d’une eau claire](docs/images/mendlands-pond.jpg) | ![Des oiseaux élevés parmi les lavandes](docs/images/mendlands-pens.jpg) |

Le premier territoire et ses dix missions se jouent déjà du début à la fin ; il reste à l’équilibrer et à l’enrichir. Le jeu est en français et en anglais, et demande Vulkan.

## Jouer

1. Installez [Evisto](https://github.com/rebisway/evisto/releases) 2.8.0 ou plus récent.
2. Téléchargez le fichier `.evo` du jeu et ouvrez-le d’un double clic.
3. Autorisez ses scripts quand Evisto le demande : tout le jeu est écrit ainsi.

Pour assembler un jeu à partir de ses sources : `.\pack.ps1 wildlands-2` sous Windows, `./pack.sh wildlands-2` sous Linux.

## Licence

[GNU Affero General Public License 3.0](LICENSE).
