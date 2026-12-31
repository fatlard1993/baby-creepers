package justfatlard.baby_creepers.gametest;

import static justfatlard.baby_creepers.gametest.Kit.check;

import justfatlard.baby_creepers.BabyCreepers;
import justfatlard.block_tip.Sighted;
import justfatlard.pandorical.gametest.Smoke;
import net.fabricmc.fabric.api.client.gametest.v1.FabricClientGameTest;
import net.fabricmc.fabric.api.client.gametest.v1.context.ClientGameTestContext;
import net.fabricmc.fabric.api.event.player.UseEntityCallback;
import net.minecraft.commands.arguments.EntityAnchorArgument;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.entity.monster.Creeper;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;

/** A baby creeper given a golden dandelion shows it on Block Tip's card, as the game's own babies do, and one that was not does not. */
public final class HeldOnTheCard implements FabricClientGameTest {
	@Override
	public void runTest(ClientGameTestContext context) {
		Smoke.run(context, Kit.MOD_ID, session -> {
			Kit.prepare(session);
			String said = Kit.ask(session, server -> {
				ServerPlayer player = session.player();
				BlockPos at = Kit.meadow(session, server.overworld(), 0, 4);
				player.teleportTo(at.getX() + 0.5, at.getY(), at.getZ() + 0.5);
				Creeper baby = EntityTypes.CREEPER.create(server.overworld(), EntitySpawnReason.COMMAND);
				baby.snapTo(at.getX() + 2.5, at.getY(), at.getZ() + 0.5);
				baby.setNoAi(true);
				baby.addTag(BabyCreepers.TAG);
				server.overworld().addFreshEntity(baby);
				player.lookAt(EntityAnchorArgument.Anchor.EYES, baby.getBoundingBox().getCenter());
				check(!Sighted.inFrontOf(player).heldYoung(), "a baby nobody gave a dandelion shows one on its card");
				player.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(Items.GOLDEN_DANDELION));
				UseEntityCallback.EVENT.invoker().interact(player, server.overworld(), InteractionHand.MAIN_HAND, baby, null);
				check(Sighted.inFrontOf(player).heldYoung(), "a baby given a dandelion shows none: " + Sighted.inFrontOf(player));
				return "ok";
			});
			check("ok".equals(said), said);
		});
		Kit.passed("HeldOnTheCard");
	}
}
