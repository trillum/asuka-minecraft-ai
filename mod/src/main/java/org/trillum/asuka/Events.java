package org.trillum.asuka;

import com.google.gson.JsonObject;
import net.minecraft.advancements.Advancement;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.core.BlockPos;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.event.ServerChatEvent;
import net.minecraftforge.event.entity.living.AnimalTameEvent;
import net.minecraftforge.event.entity.living.LivingDeathEvent;
import net.minecraftforge.event.level.BlockEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.event.entity.player.AdvancementEvent;
import net.minecraftforge.fml.common.Mod;

import java.util.Map;

@Mod.EventBusSubscriber(modid = Asuka.MODID, bus = Mod.EventBusSubscriber.Bus.FORGE)
public class Events {

    @SubscribeEvent
    public static void onAdvancementEarned(AdvancementEvent.AdvancementEarnEvent event) {
        if (event.getEntity().level().isClientSide()) return;
        if (event.getEntity() instanceof ServerPlayer player) {
            Advancement advancement = event.getAdvancement().value();
            // Recipe unlocks are hidden advancements with no display, ignore them
            if (advancement.display().isEmpty()) return;
            String id = event.getAdvancement().id().toString();

            JsonObject eventJson = Utils.formatEvent(
                    Utils.EventType.ADVANCEMENT_UNLOCKED,
                    player,
                    () -> Map.of(
                            "advancement_name", id
                    )
            );

            Asuka.WEBSOCKET_CLIENT.send(eventJson);
        }
    }

    @SubscribeEvent
    public static void onAnimalTame(AnimalTameEvent event) {
        if (event.getTamer().level().isClientSide()) return;

        JsonObject eventJson = Utils.formatEvent(
                Utils.EventType.ANIMAL_TAMED,
                (ServerPlayer) event.getTamer(),
                () -> Map.of(
                        "animal", event.getEntity().getName().getString()
                )
        );

        Asuka.WEBSOCKET_CLIENT.send(eventJson);
    }

    @SubscribeEvent
    public static void onBlockBreak(BlockEvent.BreakEvent event) {
        if (event.getPlayer().level().isClientSide()) return;

        BlockPos pos = event.getPos();
        BlockState state = event.getState();
        String blockName = state.getBlock().getName().getString();

        JsonObject eventJson = Utils.formatEvent(
                Utils.EventType.BLOCK_BREAK,
                (ServerPlayer) event.getPlayer(),
                () -> Map.of(
                        "block", blockName,
                        "block_pos", pos.toShortString()
                )
        );

        Asuka.WEBSOCKET_CLIENT.send(eventJson);
    }

    @SubscribeEvent
    public static void onMobKilled(LivingDeathEvent event) {
        if (event.getEntity().level().isClientSide()) return;
        DamageSource source = event.getSource();
        LivingEntity target = event.getEntity();
        String mobType = target.getEncodeId();

        JsonObject eventJson;

        // check if killed by a player
        if (source.getEntity() instanceof Player player && mobType != null) {

            eventJson = Utils.formatEvent(
                    Utils.EventType.MOB_KILL,
                    (ServerPlayer) player,
                    () -> Map.of(
                            "mob", mobType
                    )
            );

            Asuka.WEBSOCKET_CLIENT.send(eventJson);
        }
    }

    @SubscribeEvent
    public static void onPlayerDeath(LivingDeathEvent event) {
        if (event.getEntity().level().isClientSide()) return;

        if (!(event.getEntity() instanceof ServerPlayer victim)) {
            return;
        }

        DamageSource source = event.getSource();
        Entity attacker = source.getEntity();

        String causeId = source.getMsgId();

        JsonObject eventJson;

        if (attacker instanceof ServerPlayer killer) {

            eventJson = Utils.formatEvent(
                    Utils.EventType.PLAYER_DEATH,
                    killer,
                    () -> Map.of(
                            "victim", victim.getName().getString(),
                            "cause", causeId,
                            "killed_by_player", true,
                            "killer", killer.getName().getString()
                    )
            );

            Asuka.WEBSOCKET_CLIENT.send(eventJson);

        } else {

            eventJson = Utils.formatEvent(
                    Utils.EventType.PLAYER_DEATH,
                    victim,
                    () -> Map.of(
                            "victim", victim.getName().getString(),
                            "cause", causeId,
                            "killed_by_player", false
                    )
            );

            Asuka.WEBSOCKET_CLIENT.send(eventJson);
        }
    }

    @SubscribeEvent
    public static void onChat(ServerChatEvent event) {
        if (event.getPlayer().level().isClientSide()) return;
        String message = event.getMessage().getString();
        String playerName = event.getUsername();

        JsonObject eventJson = Utils.formatEvent(
                Utils.EventType.CHAT_MESSAGE,
                event.getPlayer(),
                () -> Map.of(
                        "message", message
                )
        );

        Asuka.WEBSOCKET_CLIENT.send(eventJson);
    }
}
