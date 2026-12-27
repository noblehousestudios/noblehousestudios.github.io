`three.js` here is [three.js](https://threejs.org) 0.188.0 (MIT, see `LICENSE-three.txt`), cut down to what `shelf.js` uses. If `shelf.js` needs another class, add its name to `three-parts.js` and build it again:

```sh
cd "$(mktemp -d)" && npm init -y && npm install three@0.188.0 esbuild
NODE_PATH=node_modules npx esbuild <this folder>/three-parts.js --bundle --minify --format=esm --outfile=<this folder>/three.js
```
