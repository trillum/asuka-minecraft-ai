package org.trillum.asuka;

import com.google.gson.Gson;
import com.google.gson.JsonObject;
import net.minecraft.client.Minecraft;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.Level;

import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.function.Supplier;

public class Utils {
    private static final Gson GSON = new Gson();

    public enum EventType {
        ADVANCEMENT_UNLOCKED("advancement_unlocked"),
        BLOCK_BREAK("block_break"),
        PLAYER_DEATH("player_death"),
        MOB_KILL("mob_kill"),
        CHAT_MESSAGE("chat_message"),
        ANIMAL_TAMED("animal_tamed");

        private final String id;

        EventType(String id) {
            this.id = id;
        }

        public String id() {
            return id;
        }
    }

    public static int getDaysPlayed(Level world) {
        return (int) (world.getDayTime() / 24000L);
    }

    public static JsonObject formatEvent(
            EventType eventType,
            ServerPlayer player,
            Supplier<Map<String, Object>> additionalData
    ) {

        JsonObject payload = new JsonObject();

        // pos
        payload.addProperty("player_pos", player.getBlockX() + "," + player.getBlockY() + "," + player.getBlockZ());

        // player
        payload.addProperty("player", player.getDisplayName().getString());

        // day
        payload.addProperty("day", getDaysPlayed(player.level()));

        // extra (Map -> JSON)
        JsonObject extraObj = GSON.toJsonTree(additionalData.get()).getAsJsonObject();
        payload.add("extra", extraObj);

        // root event object
        JsonObject event = new JsonObject();
        event.addProperty("event", eventType.id());
        event.add("payload", payload);

        return event;
    }
}
