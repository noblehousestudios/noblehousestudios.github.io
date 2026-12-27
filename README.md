<p align="center">
  <a href="https://noblehousestudios.github.io"><img src="img/banner.png" alt="Noble House Studios: the house at dusk above pictures of a rocket launch, a lamplit mine, a stone demon with a furnace in its chest and a ship under a dying star" width="100%"></a>
</p>

<h2 align="center">Our games</h2>

<p align="center">Play them here or on <a href="https://noblehousestudios.github.io">our site</a>.</p>

<table>
  <tr>
    <td width="33%" valign="top">
      <h3>Tame the Skies</h3>
      <p>A building game that starts with one mine and a few solar panels and works up to rocket launches and stranger science.</p>
      <p><a href="https://tame-the-skies.onrender.com"><b>Play it in your browser</b></a></p>
      <p><sub>Free. The first load can take a minute.</sub></p>
    </td>
    <td width="33%" valign="top">
      <h3>Deep Well</h3>
      <p>A mining game seen in cross-section. Dig down, prop up your tunnels before they cave in, and keep the lights on.</p>
      <p><a href="https://noblehousestudios.itch.io/deep-well"><b>Play it in your browser</b></a></p>
      <p><sub>Free. Still an early prototype.</sub></p>
    </td>
    <td width="33%" valign="top">
      <h3>Chaos Guardians</h3>
      <p>A dark fantasy game played from the monsters' side. Break out of a demon's cells, win over rival champions, and build strongholds on the rifts to keep six old demons down. Heroes keep coming to stop you.</p>
      <p><a href="https://noblehousestudios.itch.io/chaos-guardians"><b>Play it in your browser</b></a></p>
      <p><sub>Free. One campaign, six ages, a demon at the end of each.</sub></p>
    </td>
  </tr>
  <tr>
    <td width="33%" valign="top">
      <h3>Cinder Reach</h3>
      <p>A space exploration game about a salvage captain in debt under dying stars. Plot jumps, drive a rover through ruins, fight on a hex grid and board what you cripple.</p>
      <p><a href="https://noblehousestudios.itch.io/cinder-reach"><b>Play it in your browser</b></a></p>
      <p><sub>Free, on desktop. An early build of the first act.</sub></p>
    </td>
  </tr>
</table>

<details>
<summary>Changing this page</summary>

It is plain HTML, CSS and JavaScript with no build step, published to GitHub Pages on every push to `main`.

The shelf is `shelf.js`, drawn with [three.js](vendor/README.md). The games on it come from `boxes/games.json`. [ADDING-A-GAME.md](ADDING-A-GAME.md) says how to add one and has a prompt for it. Browsers without WebGL get the covers as flat pictures. The page has a few hidden things, all in `secrets.js`.

The pixel art comes from `art/draw.py` (`pip install pillow`, then `python3 art/draw.py`). `img/logo.png` is the studio logo and is not generated; the script builds the animated version from it. Every picture it draws uses only the colors in `PALETTE`. The fonts are Pixelify Sans and Nunito, under the licenses in `fonts/`. The fonts on the boxes are in `art/fonts`.

</details>
