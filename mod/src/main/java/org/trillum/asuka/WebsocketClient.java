package org.trillum.asuka;

import net.minecraft.client.Minecraft;
import net.minecraft.network.chat.Component;

import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URI;
import java.net.URL;
import java.net.http.HttpClient;
import java.net.http.WebSocket;
import java.nio.charset.StandardCharsets;
import java.util.concurrent.CompletionStage;

public class WebsocketClient {
    private WebSocket socket;

    public void connect() {
        HttpClient client = HttpClient.newHttpClient();

        client.newWebSocketBuilder()
                .buildAsync(URI.create("ws://localhost:8760"), new WebSocket.Listener() {

                    @Override
                    public void onOpen(WebSocket webSocket) {
                        mc.
                        Asuka.LOGGER.info("Connected to Python Server");
                        socket = webSocket;
                        webSocket.request(1);
                    }

                    @Override
                    public CompletionStage<?> onClose(WebSocket webSocket, int statusCode, String reason) {
                        Asuka.LOGGER.warn("Disconnected from Python Server: " + statusCode + " - " + reason);
                        socket = null;
                        return WebSocket.Listener.super.onClose(webSocket, statusCode, reason);
                    }

                    @Override
                    public CompletionStage<?> onText(WebSocket webSocket,
                                                     CharSequence data,
                                                     boolean last) {

                        Asuka.LOGGER.info("Received: " + data);

                        // IMPORTANT: do NOT run Minecraft logic here directly
                        // push to main thread instead

                        webSocket.request(1);
                        return null;
                    }
                });
    }

    public void send(String json) {
        if (socket != null) {
            socket.sendText(json, true);
        }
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
}
