package justfatlard.baby_creepers;

import justfatlard.block_tip.api.BlockTipApi;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.monster.Creeper;

/** Only loaded beside block-tip: a baby a golden dandelion holds shows it on the card, as the game's own babies do. */
final class CreeperTips {
	private CreeperTips() {}

	static void register() {
		try {
			BlockTipApi.heldYoung(CreeperTips::held);
		} catch (LinkageError older) {
			BlockTipApi.describeEntity((entity, player) -> held(entity) ? "Won't grow" : null);
		}
	}

	private static boolean held(Entity entity) {
		return entity instanceof Creeper baby && BabyCreepers.is(baby) && Growth.state(baby).locked();
	}
}
