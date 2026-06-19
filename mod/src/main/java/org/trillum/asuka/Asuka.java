package org.trillum.asuka;

import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.mojang.blaze3d.platform.InputConstants;
import com.mojang.logging.LogUtils;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.network.chat.Component;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.InputEvent;
import net.minecraftforge.client.event.RegisterKeyMappingsEvent;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.event.entity.player.PlayerEvent;
import net.minecraftforge.event.server.ServerStartedEvent;
import net.minecraftforge.event.server.ServerStartingEvent;
import net.minecraftforge.event.server.ServerStoppingEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.DistExecutor;
import net.minecraftforge.fml.ModLoadingContext;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.config.ModConfig;
import net.minecraftforge.fml.event.config.ModConfigEvent;
import net.minecraftforge.fml.event.lifecycle.FMLCommonSetupEvent;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.fml.javafmlmod.FMLJavaModLoadingContext;
import net.minecraftforge.fml.loading.FMLEnvironment;
import org.lwjgl.glfw.GLFW;
import org.slf4j.Logger;
import org.trillum.asuka.client.AsukaClient;

import java.util.Queue;

@Mod(Asuka.MODID)
@Mod.EventBusSubscriber(modid = Asuka.MODID, bus = Mod.EventBusSubscriber.Bus.FORGE)
public class Asuka {
    public static final String MODID = "asuka";
    public static final Logger LOGGER = LogUtils.getLogger();
    public static MinecraftServer SERVER;
    public static WebsocketClient WEBSOCKET_CLIENT;

    private static boolean configReady = false;

    public Asuka() {
        if (FMLEnvironment.dist != Dist.CLIENT) {
            LOGGER.info("You are running asuka on a dedicated server (this is not supported, yet...).");
            return;
        }
        // Register mod setup
        IEventBus modEventBus = FMLJavaModLoadingContext.get().getModEventBus();
        ModLoadingContext.get().registerConfig(ModConfig.Type.COMMON, Config.SPEC);
        modEventBus.addListener(this::commonSetup);

        DistExecutor.safeRunWhenOn(
                Dist.CLIENT,
                () -> AsukaClient::init
        );

        // Register global event listeners (your AI listener will go here)
//        MinecraftForge.EVENT_BUS.register(this);
//        MinecraftForge.EVENT_BUS.register(new Events());
    }

    private void commonSetup(final FMLCommonSetupEvent event) {
        LOGGER.info("Asuka Mod initialized, have fun ^^");
    }

    @SubscribeEvent
    public static void onServerStarted(ServerStartedEvent event) {
        SERVER = event.getServer();
        event.getServer().execute(() -> {
            WEBSOCKET_CLIENT = new WebsocketClient();
            WEBSOCKET_CLIENT.connect();
        });
    }

    @SubscribeEvent
    public static void onServerStop(ServerStoppingEvent event) {
        WEBSOCKET_CLIENT.close();
        WEBSOCKET_CLIENT = null;
    }

    @SubscribeEvent
    public static void onPlayerLogin(PlayerEvent.PlayerLoggedInEvent event) {
        if (event.getEntity() instanceof ServerPlayer player) {
            player.sendSystemMessage(Component.literal("Running Asuka v2.0!"));
        }
    }

    @SubscribeEvent
    public static void onServerTick(TickEvent.ServerTickEvent event) {
        if (WEBSOCKET_CLIENT == null) return;

        Queue<String> incoming = WEBSOCKET_CLIENT.getIncoming();
        if (incoming == null) return;

        String msg;
        while ((msg = incoming.poll()) != null) {
            handleMessage(msg);
        }
    }

    private static void handleMessage(String json) {
        JsonObject obj = JsonParser.parseString(json).getAsJsonObject();

        String type = obj.get("type").getAsString();

        switch (type) {
            case "talk_start":
                LOGGER.info("start talk");
                break;

            case "talk_end":
                LOGGER.info("stop talk");
                break;

            case "audio":
                LOGGER.info("audio");
                break;
        }
    }
}
