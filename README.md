<p align="center">
  <a href="https://noblehousestudios.github.io"><img src="img/banner.png" alt="Noble House Studios: the house at dusk, with a rocket launch on one side and a lamplit mine on the other" width="100%"></a>
</p>

<h2 align="center">Come in, the fire's going.</h2>

<p align="center">Pick a game and stay a while, or <a href="https://noblehousestudios.github.io">visit the house</a>.</p>

<table>
  <tr>
    <td width="50%" valign="top">
      <h3>Tame the Skies</h3>
      <p>Start with one mine and a solar array. Build up to a launch pad, then keep going until you're rewriting the laws of physics.</p>
      <p><a href="https://tame-the-skies.onrender.com"><b>Play it in your browser</b></a></p>
      <p><sub>Free. The first visit can take a minute to wake up.</sub></p>
    </td>
    <td width="50%" valign="top">
      <h3>Deep Well</h3>
      <p>One miner, one shaft, a long way down. Shore up the roof, keep the lamps lit, and find out what the rock is holding back.</p>
      <p><a href="https://noblehousestudios.itch.io/deep-well"><b>Play it in your browser</b></a></p>
      <p><sub>Free. An early prototype.</sub></p>
    </td>
  </tr>
</table>

<details>
<summary>Changing this page</summary>

It is plain HTML and CSS with no build step, published to GitHub Pages on every push to `main`. Each game is one `<article class="game">` in `index.html`.

The pixel art comes from `art/draw.py` (`pip install pillow`, then `python3 art/draw.py`). `img/logo.png` is the studio logo and is not generated; the script builds the animated version from it. Every picture uses only the colors in `PALETTE`. The fonts are Pixelify Sans and Nunito, under the licenses in `fonts/`.

</details>
