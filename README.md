<p align="center">
  <a href="https://noblehousestudios.github.io"><img src="img/share.jpg" alt="The Noble House Studios sign above a wooden shelf with four boxed games: Tame the Skies, Deepwell, Chaos Guardians and Cinder Reach" width="100%"></a>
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
      <h3>Deepwell</h3>
      <p>A mining game seen in cross-section. Prop the roof, drain the water, watch your lamp for gas, and get the ore home.</p>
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
    <td width="33%" valign="top">
      <h3>Ground Up</h3>
      <p>Check the five-day forecast. Shape a hillside, slow the runoff and give your first patch of grass a chance to take root.</p>
      <p><a href="https://noblehousestudios.itch.io/ground-up"><b>Play it in your browser</b></a></p>
      <p><sub>Free in your desktop browser. Work in progress.</sub></p>
    </td>
    <td width="33%" valign="top">
      <h3>Scrying</h3>
      <p>An unsigned letter asks you to meet someone at the pond. Walk your old village twenty years apart and piece together who used to meet you there.</p>
      <p><a href="https://noblehousestudios.itch.io/scrying"><b>Play it in your browser</b></a></p>
      <p><sub>Free in your desktop browser. Work in progress.</sub></p>
    </td>
  </tr>
</table>

<details>
<summary>Changing this page</summary>

It is plain HTML, CSS and JavaScript with no build step, published to GitHub Pages on every push to `main`.

The shelf is `shelf.js`, drawn with [three.js](vendor/README.md). The games on it come from `boxes/games.json`. [ADDING-A-GAME.md](ADDING-A-GAME.md) says how to add one and has a prompt for it. While the shelf loads, the page shows a picture of it, `img/shelf-wide.webp` or `img/shelf-tall.webp`. `node art/boxes.mjs none` takes those again; run it after any change to how the shelf looks. Browsers without WebGL get the covers as flat pictures. The page has a few hidden things, all in `secrets.js`.

The sign, the room by the fire and the toy rocket are Blender scenes in `art/room`, run the same way as the covers. `flames.py` there draws the fire. The colors and type of the page are the ones on the boxes and price tags.

The pixel art from the first version of the page is no longer shown on it, apart from the logo. It comes from `art/draw.py` (`pip install pillow`, then `python3 art/draw.py`). `img/logo.png` is the studio logo and is not generated; the script builds the animated version from it. Every picture it draws uses only the colors in `PALETTE`. The fonts are Archivo Black and Archivo Narrow, under the license in `fonts/`. The other fonts on the boxes are in `art/fonts`.

</details>
