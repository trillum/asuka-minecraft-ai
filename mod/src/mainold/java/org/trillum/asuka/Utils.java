package org.trillum.asuka;

import com.mojang.blaze3d.platform.InputConstants;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.network.chat.Component;
import net.minecraft.world.level.Level;
import net.minecraftforge.client.event.InputEvent;
import net.minecraftforge.client.event.RegisterKeyMappingsEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.loading.FMLEnvironment;
import org.lwjgl.glfw.GLFW;

import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.util.function.Supplier;

public class Utils {
    static Minecraft mc = Minecraft.getInstance();

    public static void sendEvent(String eventType, Supplier<String> additionalData, Level level, int x, int y, int z, String playerName) {
        String json = String.format(
                "{\"event\":\"%s\",%s,\"x\":%d,\"y\":%d,\"z\":%d,\"player\":\"%s\",\"day\":%d}",
                eventType,
                additionalData.get(),
                x, y, z,
                playerName,
                getDaysPlayed(level)
        );

        sendToServer(json);
    }

    public static int getDaysPlayed(Level world) {
        return (int) (world.getDayTime() / 24000L);
    }

    public static void sendToServer(String json) {
        new Thread(() -> {
            try {
                URL url = new URL("http://127.0.0.1:5000/event");
                HttpURLConnection connection = (HttpURLConnection) url.openConnection();
                connection.setRequestMethod("POST");
                connection.setDoOutput(true);
                connection.setRequestProperty("Content-Type", "application/json");

                try (OutputStream os = connection.getOutputStream()) {
                    os.write(json.getBytes(StandardCharsets.UTF_8));
                }

                int code = connection.getResponseCode();
                if (code != 200) {
                    Asuka.LOGGER.warn("Server responded with error: " + code);
                }
            } catch (Exception e) {
                mc.player.sendSystemMessage(Component.literal("Failed to send event to server."));
                Asuka.LOGGER.warn("Failed to send event to Flask server");
            }
        }).start();
    }

    public static boolean isPythonInstalled() {
        try {
            Process process = new ProcessBuilder("python", "--version").start();
            process.waitFor();
            return process.exitValue() == 0;
        } catch (Exception e) {
            return false;
        }
    }
}
