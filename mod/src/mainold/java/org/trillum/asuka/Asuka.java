package org.trillum.asuka;

import com.mojang.blaze3d.platform.InputConstants;
import com.mojang.logging.LogUtils;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.TitleScreen;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.InputEvent;
import net.minecraftforge.client.event.RegisterKeyMappingsEvent;
import net.minecraftforge.client.event.ScreenEvent;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.event.entity.player.PlayerEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.event.lifecycle.FMLCommonSetupEvent;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.fml.event.lifecycle.FMLLoadCompleteEvent;
import net.minecraftforge.fml.javafmlmod.FMLJavaModLoadingContext;
import net.minecraftforge.fml.loading.FMLEnvironment;
import org.lwjgl.glfw.GLFW;
import org.slf4j.Logger;
import org.trillum.asuka.gui.PythonRequiredScreen;

@Mod(Asuka.MODID)
public class Asuka {
    public static final String MODID = "asuka";
    public static final Logger LOGGER = LogUtils.getLogger();

    public Asuka() {
        if (FMLEnvironment.dist != Dist.CLIENT) {
            LOGGER.info("You are running asuka on a dedicated server (this is not supported, yet...).");
            return;
        }
        // Register mod setup
        IEventBus modEventBus = FMLJavaModLoadingContext.get().getModEventBus();
        modEventBus.addListener(this::commonSetup);

        // Register global event listeners (your AI listener will go here)
        MinecraftForge.EVENT_BUS.register(this);
        MinecraftForge.EVENT_BUS.register(new EventListener());
        KeyHandler.init();
    }

    private void commonSetup(final FMLCommonSetupEvent event) {
        LOGGER.info("Asuka mod initialized. Listening for Minecraft events...");
    }

    @SubscribeEvent
    public void onPlayerLogin(PlayerEvent.PlayerLoggedInEvent event) {
//        if (!Utils.isPythonInstalled()) {
//            Minecraft.getInstance().execute(() -> {
//                LOGGER.info("doing thingy");
//                Minecraft.getInstance().setScreen(new PythonRequiredScreen());
//            });
//        }

        if (event.getEntity() instanceof ServerPlayer player) {
            player.sendSystemMessage(Component.literal("Running Asuka V1.03!"));
        }
    }

    public class KeyHandler {

        public static KeyMapping myKey;

        public static void init() {
            MinecraftForge.EVENT_BUS.register(KeyHandler.class);
        }

        @SubscribeEvent
        public static void registerKeys(RegisterKeyMappingsEvent event) {
            myKey = new KeyMapping("key.toggle_ai.desc", GLFW.GLFW_KEY_H, "key.categories.misc");
            event.register(myKey);
        }

        @SubscribeEvent
        public static void onKeyInput(InputEvent.Key event) {
            // Check if key was just pressed (not held)
            if (event.getAction() == GLFW.GLFW_PRESS) {
                if (myKey != null) {
                    InputConstants.Key key = InputConstants.getKey(event.getKey(), event.getScanCode());
                    if (myKey.isActiveAndMatches(key)) {
                        // Toggle AI config
                        Config.setEnabled(!Config.Enabled);

                        // Send chat message
                        if (Minecraft.getInstance().player != null) {
                            Minecraft.getInstance().player.sendSystemMessage(
                                    Component.literal(Config.Enabled ? "Enabled AI." : "Disabled AI.")
                            );
                        }
                    }
                }
            }
        }
    }
}
