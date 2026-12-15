# Relavium Catalog mark

[Source PNG](relavium-catalog.png) is the 1254 × 1254 catalog-tab robot. The source and all exports preserve the transparent corners.

The [catalog station](catalog-station.jpg) is the lakeside variant of the Relavium station illustrations, resized for the catalog header. The catalog shares the [lost trail illustration](catalog-lost-trail.jpg), [DM Sans](fonts/dm-sans-license.txt) and [Fraunces](fonts/fraunces-license.txt) with the [Relavium website](https://relavium.ai/). The build serves the artwork and fonts from its own versioned assets.

| Use | PNG sizes |
| --- | --- |
| Favicons and small controls | [16](png/relavium-catalog-16.png), [20](png/relavium-catalog-20.png), [24](png/relavium-catalog-24.png), [32](png/relavium-catalog-32.png), [40](png/relavium-catalog-40.png), [48](png/relavium-catalog-48.png) px |
| App and touch icons | [64](png/relavium-catalog-64.png), [96](png/relavium-catalog-96.png), [128](png/relavium-catalog-128.png), [180](png/relavium-catalog-180.png), [192](png/relavium-catalog-192.png), [256](png/relavium-catalog-256.png) px |
| High-resolution use | [512](png/relavium-catalog-512.png), [1024](png/relavium-catalog-1024.png) px |

The catalog build uses the [32 px favicon](../../site/favicon.png), the [64 px header mark](png/relavium-catalog-64.png) and the [180 px Apple touch icon](png/relavium-catalog-180.png). To regenerate the exports, run these commands from the repository root on macOS.

```sh
for size in 16 20 24 32 40 48 64 96 128 180 192 256 512 1024; do
  sips -z "$size" "$size" assets/brand/relavium-catalog.png \
    --out "assets/brand/png/relavium-catalog-$size.png"
done
cp assets/brand/png/relavium-catalog-32.png site/favicon.png
```
