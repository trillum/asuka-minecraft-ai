package org.trillum.asuka;

import com.google.gson.Gson;
import com.google.gson.JsonObject;
import net.minecraft.client.Minecraft;
import net.minecraft.network.chat.Component;
import net.minecraft.server.MinecraftServer;
import net.minecraftforge.server.ServerLifecycleHooks;

import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URI;
import java.net.URL;
import java.net.http.HttpClient;
import java.net.http.WebSocket;
import java.nio.charset.StandardCharsets;
import java.util.UUID;
import java.util.concurrent.CompletionStage;
import java.util.concurrent.ConcurrentLinkedQueue;

public class WebsocketClient {
    private static final Gson GSON = new Gson();

    private ConcurrentLinkedQueue<String> incoming = new ConcurrentLinkedQueue<>();
    private volatile WebSocket socket;

    public ConcurrentLinkedQueue<String> getIncoming() {
        return incoming;
    }

    public void connect() {
        if (socket != null) return;
        HttpClient client = HttpClient.newHttpClient();

        client.newWebSocketBuilder()
                .buildAsync(URI.create("ws://localhost:" + Config.PORT.get().toString()), new WebSocket.Listener() {

                    @Override
                    public void onOpen(WebSocket webSocket) {
                        Asuka.SERVER.sendSystemMessage(Component.literal("Connected to Server"));
                        Asuka.LOGGER.info("Connected to Python Server");
                        socket = webSocket;
                        webSocket.request(1);
                    }

                    @Override
                    public CompletionStage<?> onClose(WebSocket webSocket, int statusCode, String reason) {
                        Asuka.SERVER.sendSystemMessage(Component.literal("Disconnected from Server: " + reason));
                        Asuka.LOGGER.warn("Disconnected from Python Server: " + statusCode + " - " + reason);
                        socket = null;
                        return WebSocket.Listener.super.onClose(webSocket, statusCode, reason);
                    }

                    @Override
                    public void onError(WebSocket webSocket, Throwable error) {
//                        for (int i = 0; i < 9; i++) {
//                            Asuka.LOGGER.error(String.valueOf(Component.literal("Error: " + error.getMessage())));
//                        }

                        socket = null;
                        WebSocket.Listener.super.onError(webSocket, error);
                    }

                    @Override
                    public CompletionStage<?> onText(WebSocket webSocket,
                                                     CharSequence data,
                                                     boolean last) {

                        Asuka.LOGGER.info("Received: " + data);
                        incoming.add(data.toString());
                        webSocket.request(1);
                        return null;
                    }
                });
    }

    public void send(JsonObject json) {
        if (socket == null || socket.isOutputClosed() || socket.isInputClosed()) return;

        try {
            JsonObject clone = json.deepCopy();
            clone.addProperty("timestamp", System.currentTimeMillis() / 1000);
            clone.addProperty("id", UUID.randomUUID().toString());
            String jsonString = GSON.toJson(clone);

            socket.sendText(jsonString, true)
                    .whenComplete((v, e) -> {
                        if (e != null) {
                            Asuka.LOGGER.warn("Failed to send event to Websocket server:", e);
                        }
                    });
        } catch (Exception e) {
            Asuka.LOGGER.warn("Failed to send event to Websocket server: " + e.getMessage());
        }
    }

    public void close() {
        if (socket != null) {
            socket.sendClose(WebSocket.NORMAL_CLOSURE, "bye");
        }
    }
}
