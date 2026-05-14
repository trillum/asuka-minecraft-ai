package org.trillum.asuka;

import net.minecraft.advancements.Advancement;
import net.minecraft.client.Minecraft;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.core.BlockPos;
import net.minecraftforge.client.event.ClientChatEvent;
import net.minecraftforge.event.entity.living.AnimalTameEvent;
import net.minecraftforge.event.entity.living.LivingDeathEvent;
import net.minecraftforge.event.level.BlockEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.event.entity.player.AdvancementEvent;

import static org.trillum.asuka.WebsocketClient.sendEvent;

public class EventListener {

    @SubscribeEvent
    public void onAdvancementEarned(AdvancementEvent.AdvancementEarnEvent event) {
        if (event.getEntity() instanceof ServerPlayer player) {
            Advancement advancement = event.getAdvancement().value();
            String id = event.getAdvancement().id().toString();

            sendEvent("advancement_unlocked", () -> String.format(
                    "\"advancement_name\":\"%s\"", id
            ), player.level(), player.getBlockX(), player.getBlockY(), player.getBlockZ(), player.getName().getString());
        }
    }

    @SubscribeEvent
    public void onAnimalTame(AnimalTameEvent event) {
        if (event.getTamer().level().isClientSide()) return;

        sendEvent("animal_tamed", () -> String.format(
                "\"animal\":\"%s\"", event.getEntity().getName()
        ), event.getTamer().level(), event.getTamer().getBlockX(), event.getTamer().getBlockY(), event.getTamer().getBlockZ(), event.getTamer().getName().getString());
    }

    @SubscribeEvent
    public void onBlockBreak(BlockEvent.BreakEvent event) {
        if (event.getPlayer().level().isClientSide()) return;

        BlockPos pos = event.getPos();
        BlockState state = event.getState();
        String blockName = state.getBlock().getName().toString();

        sendEvent("block_break", () -> String.format(
                "\"block\":\"%s\"", blockName
        ), event.getPlayer().level(), pos.getX(), pos.getY(), pos.getZ(), event.getPlayer().getName().getString());
    }

    @SubscribeEvent
    public void onEntityDeath(LivingDeathEvent event) {
        if (event.getEntity() instanceof ServerPlayer player) {
            DamageSource cause = event.getSource();
            String causeId = cause.getMsgId();

            sendEvent("player_death", () -> String.format(
                    "\"cause\":\"%s\"", causeId
            ), player.level(), player.getBlockX(), player.getBlockY(), player.getBlockZ(), player.getName().getString());
            return;
        }

        DamageSource source = event.getSource();
        if (source.getEntity() instanceof Player killer && !event.getEntity().level().isClientSide()) {
            LivingEntity target = event.getEntity();
            String mobType = target.getEncodeId();

            sendEvent("mob_kill", () -> String.format(
                    "\"mob\":\"%s\"", mobType
            ), target.level(), target.blockPosition().getX(), target.blockPosition().getY(), target.blockPosition().getZ(), killer.getName().getString());
        }
    }

    @SubscribeEvent
    public void onClientChat(ClientChatEvent event) {
        String message = String.valueOf(event.getMessage());

        var player = Minecraft.getInstance().player;
        if (player == null) return;

        sendEvent("chat", () -> String.format(
                "\"message\":\"%s\"", message
        ), player.level(), player.blockPosition().getX(), player.blockPosition().getY(), player.blockPosition().getZ(), player.getName().getString());
    }
}
