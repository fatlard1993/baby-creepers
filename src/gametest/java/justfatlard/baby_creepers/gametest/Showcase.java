package justfatlard.baby_creepers.gametest;

import justfatlard.baby_creepers.BabyCreepers;
import justfatlard.baby_creepers.Spores;
import justfatlard.pandorical.api.PandoricalApi;
import justfatlard.pandorical.gametest.Pictures;
import net.fabricmc.fabric.api.client.gametest.v1.FabricClientGameTest;
import net.fabricmc.fabric.api.client.gametest.v1.context.ClientGameTestContext;
import net.fabricmc.fabric.api.client.gametest.v1.context.TestServerConnection;
import net.fabricmc.fabric.api.client.gametest.v1.context.TestServerContext;
import net.fabricmc.fabric.api.client.gametest.v1.context.TestSingleplayerContext;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.entity.monster.Creeper;
import net.minecraft.world.phys.Vec3;

/**
 * The picture for the readme: a grown creeper with its babies in the grass, and the green fog
 * a blast left behind them.
 */
public final class Showcase implements FabricClientGameTest {
	private static final long SEED = 20261218L;

	@Override
	public void runTest(ClientGameTestContext context) {
		// Only a picture comes of this, so without -Ppictures its world is not built at all.
		if (!Pictures.wanted()) return;
		try (TestSingleplayerContext world = Pictures.world(context, SEED)) {
			TestServerContext server = world.getServer();
			TestServerConnection connection = world.getConnection();
			server.waitFor(s -> PandoricalApi.isContentReady(connection.getServerPlayer()));
			// Peaceful takes every creeper away.
			server.runCommand("difficulty normal");
			Pictures.stage(context, server, Pictures.MORNING);

			BlockPos lawn = server.computeOnServer(s -> {
				BlockPos spawn = connection.getServerPlayer().blockPosition();
				BlockPos flat = Pictures.flattest(s.overworld(), spawn, "minecraft:plains", 600, 16);
				return flat == null ? spawn : flat;
			});
			Pictures.look(server, Vec3.atBottomCenterOf(lawn).add(0, 4, -8), Vec3.atBottomCenterOf(lawn));
			Pictures.settle(context, connection);

			Vec3 centre = server.computeOnServer(s -> {
				ServerLevel level = s.overworld();
				BlockPos ground = Pictures.ground(level, lawn.getX(), lawn.getZ());
				Pictures.clearAround(level, ground, 8, 6);
				Vec3 at = Vec3.atBottomCenterOf(ground);
				place(level, at.add(0.2, 0, 0.6), 190F, false);
				place(level, at.add(-1.5, 0, -0.6), 160F, true);
				place(level, at.add(1.6, 0, -0.9), 205F, true);
				place(level, at.add(-0.3, 0, -1.9), 175F, true);
				// What one more left: a creeper gone off behind them, its fog drifting in the grass.
				Creeper gone = place(level, at.add(3.5, 0, 5.0), 0F, false);
				Spores.burst(level, gone, 3F);
				gone.discard();
				return at;
			});
			context.waitTicks(10);
			Vec3 subject = centre.add(0.3, 0.7, 0.8);
			Vec3 camera = server.computeOnServer(s -> Pictures.vantage(s.overworld(), subject, 6.5, 0.2, 185));
			if (camera == null) throw new AssertionError("nowhere near the creepers can see them");
			Pictures.look(server, camera, subject);
			Pictures.shoot(context, connection, "creeper-family");
		}
	}

	/** Standing still, turned to {@code yaw}. */
	private static Creeper place(ServerLevel level, Vec3 at, float yaw, boolean baby) {
		Creeper creeper = EntityTypes.CREEPER.create(level, EntitySpawnReason.COMMAND);
		creeper.snapTo(at.x, at.y, at.z, yaw, 0F);
		creeper.setYHeadRot(yaw);
		creeper.setYBodyRot(yaw);
		creeper.setNoAi(true);
		creeper.setPersistenceRequired();
		level.addFreshEntity(creeper);
		if (baby) BabyCreepers.become(creeper);
		return creeper;
	}
}
