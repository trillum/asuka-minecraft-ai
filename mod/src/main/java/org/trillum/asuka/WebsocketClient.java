package org.trillum.asuka;

import net.minecraft.client.Minecraft;
import net.minecraft.network.chat.Component;

import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.charset.StandardCharsets;

public class WebsocketServer {
    static Minecraft mc = Minecraft.getInstance();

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
}
