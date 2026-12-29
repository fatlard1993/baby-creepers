# Baby Creepers

<a href="https://fatlard1993.github.io/ender-index/mod/github/fatlard1993/baby-creepers"><img src="https://fatlard1993.github.io/ender-index/badge.svg" alt="Get it on ender index"></a>

Creepers have babies now, and they grow out of the lawn. A creeper bursts into a fog of spores instead of a crater: the blast still hurts, no block breaks, and the grass it reaches may sprout baby creepers, a minute or two later or the next night.

![A grown creeper and three baby creepers standing in a meadow, a green spore cloud drifting in the grass behind them](screenshots/creeper-family.jpg)

A creeper going off is still the worst moment of your evening: the same hiss, the same blast, the same damage and knockback to everything nearby. What changes is what it leaves. There is no hole in your wall or your lawn. There is a green fog where the creeper stood, drifting and thinning for a few seconds, and somewhere in the grass around it the spores have taken.

## What it does

- **The blast still hurts, and breaks nothing.** Damage and knockback are as vanilla; where the crater would be, a green spore cloud the size of the blast is gone in six seconds.
- **Grass the blast reaches may be infected**, one block in twenty, and hatches a baby creeper one to three minutes later or the next night. Break it, mow it or till it before then and nothing hatches.
- **A baby creeper** is half the size and half the health of a grown one, half again as fast, with half the blast radius, and it grows up after twenty minutes.
- **A golden dandelion keeps a baby a baby, and makes it friendly.** A creeper spawn egg used on a creeper hatches a baby for certain.

## What one looks like

A baby creeper is shaped like a baby: a big head on a short body and stubby legs, 14 pixels tall. It keeps the creeper's own texture, walk and swell, and its charged glow when lightning strikes it.

## Learn more

- [The blast and infected grass](docs/blast-and-grass.md): the blast before and now, how much grass a creeper infects, the two clocks it hatches on, and what stops it.
- [Baby creepers](docs/babies.md): a baby beside a grown creeper, growing up, the golden dandelion, and hatching one from a spawn egg.

## For server owners

Server-side, with [Fabric API](https://modrinth.com/mod/fabric-api) and [Pandorical](https://github.com/fatlard1993/pandorical). Players need Pandorical on their own game as well: a server running it turns away a Java game without it.

### None of it is new

No new blocks, no new mobs. Infected grass is vanilla grass with particles over it, and a baby is a vanilla creeper at half size, because size travels as one of the game's own attributes. That is why a client needs nothing installed; Pandorical only changes its proportions.

**Removing this mod** brings back block damage. Babies stay small, because their size is saved on the mob. Grass that was infected stays plain grass.

### Pandorical

Pandorical is required on the server; the mod will not load without it. It introduces the mod to players who join, and tells returning players what changed.

**With Pandorical client-side**, babies are drawn with the baby model (see [What one looks like](#what-one-looks-like)). **Without it**, nothing is lost but their proportions. On a vanilla client a baby is a grown creeper at half size: about as tall, with a smaller head and longer legs. Nothing else differs.

### Datapacks and commands

Which blocks spores take root in is the block tag `baby-creepers-justfatlard:sporeable`. A datapack can add to it.

For a baby for certain: `/summon creeper ~ ~ ~ {Tags:["baby_creeper"]}`. Which creeper is a baby is written on it as a scoreboard tag, `baby_creeper`, saved with the mob and readable with `/tag`.

### Development

Building, the icon and the tests are in [DEVELOPMENT.md](DEVELOPMENT.md).

### License

MIT, see [LICENSE](LICENSE).
