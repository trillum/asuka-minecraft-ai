package org.trillum.asuka;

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
    static Minecraft mc = Minecraft.getInstance();

    public enum EventType {
        ADVANCEMENT_UNLOCKED("advancement_unlocked"),
        BLOCK_BREAK("block_break"),
        ENTITY_DEATH("entity_death");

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

    public static String formatEvent(
            String eventType,
            Supplier<Map<String, Object>> additionalData,
            Level level,
            BlockPos pos,
            ServerPlayer player
    ) {

        String playerName = player.getDisplayName().getString();

        Map<String, Object> payload = JsonBuilder.obj(
                JsonBuilder.kv("pos", JsonBuilder.pos(pos)),
                JsonBuilder.kv("player", playerName),
                JsonBuilder.kv("day", getDaysPlayed(level)),
                JsonBuilder.kv("extra", additionalData.get())
        );

        Map<String, Object> event = JsonBuilder.obj(
                JsonBuilder.kv("event", eventType),
                JsonBuilder.kv("payload", payload)
        );

        event = JsonBuilder.finalize(event);

        return JsonSerializer.toJson(event);
    }

    public class JsonBuilder {

        public static Map<String, Object> obj(Pair... pairs) {
            Map<String, Object> map = new HashMap<>();
            for (Pair p : pairs) {
                map.put(p.key, p.value);
            }
            return map;
        }

        public static Pair kv(String key, Object value) {
            return new Pair(key, value);
        }

        public static Map<String, Object> pos(BlockPos pos) {
            return obj(
                    kv("x", pos.getX()),
                    kv("y", pos.getY()),
                    kv("z", pos.getZ())
            );
        }

        public static Map<String, Object> finalize(Map<String, Object> map) {
            map.put("timestamp", System.currentTimeMillis());
            map.put("id", UUID.randomUUID().toString());
            return map;
        }

        public static class Pair {
            String key;
            Object value;

            Pair(String key, Object value) {
                this.key = key;
                this.value = value;
            }
        }
    }

    public class JsonSerializer {

        public static String toJson(Object obj) {
            StringBuilder sb = new StringBuilder();
            writeValue(sb, obj);
            return sb.toString();
        }

        private static void writeValue(StringBuilder sb, Object obj) {

            if (obj == null) {
                sb.append("null");
                return;
            }

            // Map -> JSON object
            if (obj instanceof Map<?, ?> map) {
                sb.append("{");

                boolean first = true;
                for (Map.Entry<?, ?> entry : map.entrySet()) {
                    if (!first) sb.append(",");
                    first = false;

                    sb.append("\"")
                            .append(escape(entry.getKey().toString()))
                            .append("\":");

                    writeValue(sb, entry.getValue());
                }

                sb.append("}");
                return;
            }

            // List -> JSON array
            if (obj instanceof List<?> list) {
                sb.append("[");
                boolean first = true;

                for (Object item : list) {
                    if (!first) sb.append(",");
                    first = false;
                    writeValue(sb, item);
                }

                sb.append("]");
                return;
            }

            // String -> JSON string
            if (obj instanceof String s) {
                sb.append("\"").append(escape(s)).append("\"");
                return;
            }

            // Numbers + booleans
            if (obj instanceof Number || obj instanceof Boolean) {
                sb.append(obj);
                return;
            }

            // Fallback (treat as string)
            sb.append("\"").append(escape(obj.toString())).append("\"");
        }

        private static String escape(String s) {
            return s
                    .replace("\\", "\\\\")
                    .replace("\"", "\\\"")
                    .replace("\n", "\\n")
                    .replace("\r", "\\r")
                    .replace("\t", "\\t");
        }
    }
}
