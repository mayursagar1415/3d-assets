# Moss, Liverwort & Bryophyte Types — Botanical & 3D Procedural Research

In **WildGrass**, the **Old Wall** preset grows moss into corners, joints, and damp surfaces first. In nature, "moss" is not one single shape—bryophytes (true mosses, liverworts, hornworts) and moss-like lichens span radically different 3D morphologies: **lobed "little lips" (thallose rosettes), frosted domes, tall red-stalked spore capsules, lacy feather sprays, windblown broom tufts, antler-like branches, and draping curtains.**

---

## 1. Core Botanical Groups

1. **Acrocarpous Mosses (Cushion / Upright):** Grow vertically in tight buns or turfs; spore capsules sprout from shoot tips (e.g., *Grimmia*, *Tortula*, *Polytrichum*, *Leucobryum*).
2. **Pleurocarpous Mosses (Sheet / Feather / Carpet):** Creep horizontally with fern-like branching mats; spore stalks emerge from stem sides (e.g., *Homalothecium*, *Hypnum*, *Thuidium*).
3. **Liverworts (*Marchantiophyta*):** Distinct non-moss bryophytes. **Thallose liverworts** grow as flat, fleshy, **lip-like lobed ribbons** (*thalli*) with tiny cupules and umbrella stalks—this is the classic **"little lips"** moss look on damp brick and stone.
4. **Hornworts (*Anthocerotophyta*):** Flat, ruffled rosette thalli that send up slender **horn-like spore spikes**.
5. **Moss-Like Lichens & Epiphytes:** Often grouped as moss in 3D art—**Reindeer Moss** (*Cladonia* lichen antlers), **Crustose Apothecia Lichen** (crusty scales with bright orange/red cup "lips"), and **Spanish Moss** (draping bromeliad tendrils).

---

## 2. All 16 Moss Types Implemented in the 3D Demo

| # | Common / 3D Name | Botanical Example | 3D Silhouette & Key Features | Natural Habitat |
|---|---|---|---|---|
| **01** | **Thallose Liverwort ("Little Lips")** | *Marchantia polymorpha* | Flat bifurcated **lip-like green lobes**, wavy ruffled edges, tiny gemmae cups | Damp brick, mortar, shaded stone |
| **02** | **Wall Screw-Moss** | *Tortula muralis* | Hoary grey-green cushions bristling with **tall reddish-orange spore stalks (setae)** | Old lime-mortar walls & concrete |
| **03** | **Grey-Cushioned Grimmia** | *Grimmia pulvinata* | Tight dome pincushions frosted with **silvery hair-points** | Exposed stone & roof tiles |
| **04** | **Silky Wall Feather-Moss** | *Homalothecium sericeum* | Glossy golden-green **creeping feathery sprays** hugging surfaces | Vertical limestone & bark |
| **05** | **Haircap Star-Moss** | *Polytrichum commune* | Tall upright **star-burst miniature pine stalks** with spiky leaf whorls | Woodland banks & damp crevices |
| **06** | **Sphagnum Peat Moss** | *Sphagnum capillifolium* | Spongy crimson-olive stems crowned with puffy **star-shaped capitulum heads** | Bogs, wet hollows & acidic soil |
| **07** | **Broom Fork-Moss (Mood Moss)** | *Dicranum scoparium* | Lush emerald **"windblown" swept-back curved silky tufts** | Rocks, logs & forest floors |
| **08** | **Delicate Fern Moss** | *Thuidium delicatulum* | Multi-tiered **lacy triangular miniature fern fronds** layered flat | Shaded damp stone & wood |
| **09** | **Ruffled Sheet / Carpet Moss** | *Hypnum cupressiforme* | Dense overlapping **wavy scaly green-gold ribbons** forming thick mats | Walls, tree roots & soil |
| **10** | **Hornwort Rosette** | *Anthoceros agrestis* | Ruffled dark-jade thallus lobes with **curved tapering horn-like sporophytes** | Wet clay, stream edges & mortar |
| **11** | **Umbrella Moss** | *Splachnum luteum* | Delicate mossy base sending up **slender stalks with flared umbrella skirts** | Boreal wetlands & organic hollows |
| **12** | **Reindeer Lichen Moss** | *Cladonia rangiferina* | Pale silver-mint **coral-like branching antlers** | Alpine rock, heathland & dry stone |
| **13** | **Spanish Hanging Moss** | *Tillandsia usneoides* | Pale sage-grey **draping curtain tendrils** cascading over cube edges | Humid branches & stone ledges |
| **14** | **Goblin's Gold (Luminous Moss)** | *Schistostega pennata* | Tiny dark-emerald pads dotted with **bioluminescent gold-green light-lens beads** | Dark caves & deep stone crevices |
| **15** | **Crustose Cup Lichen ("Fire Lips")** | *Xanthoria / Cladonia* | Flat scaly charcoal/slate crust with **bright orange-red saucer/lip cups (apothecia)** | Sun-baked volcanic & granite stone |
| **16** | **Aquatic Java Filament Moss** | *Taxiphyllum barbieri* | Tangled spiky dark-viridian **branched creeping filaments** | Waterfalls, splash zones & wet stone |

---

## 3. How "Old Wall" Growth Works in 3D

1. **Crevice & Edge First Masking:** Concave corners, mortar joints, and outer edges have lower growth thresholds (`0.00 – 0.38`), so moss anchors there first.
2. **Surface Spread (`Growth 0% → 100%`):** As the dial increases, each species scales up from tiny spore buds to full cushions, lobes, or stalks while spreading inward across exposed flat faces.
3. **Micro-Color Variation:** Each instance shifts hue/brightness slightly so cushions and mats avoid looking flat or repetitive.
