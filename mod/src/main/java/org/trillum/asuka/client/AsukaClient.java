package org.trillum.asuka.client;

import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.fml.ModLoadingContext;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.config.ModConfig;
import net.minecraftforge.fml.event.lifecycle.FMLClientSetupEvent;
import net.minecraftforge.fml.javafmlmod.FMLJavaModLoadingContext;

@Mod.EventBusSubscriber(
        modid = "mymod",
        bus = Mod.EventBusSubscriber.Bus.MOD,
        value = Dist.CLIENT
)
public class AsukaClient {

    public static void init() {
        FMLJavaModLoadingContext.get()
                .getModEventBus()
                .addListener(AsukaClient::clientSetup);
    }

    private static void clientSetup(FMLClientSetupEvent event) {
        ModLoadingContext.get().registerConfig(ModConfig.Type.CLIENT, ClientConfig.SPEC);

        // renderer registration
        // screens
        // key mappings
    }
}