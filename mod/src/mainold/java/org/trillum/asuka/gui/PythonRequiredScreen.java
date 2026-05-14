package org.trillum.asuka.gui;

import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import net.minecraft.Util;

public class PythonRequiredScreen extends Screen {

    public PythonRequiredScreen() {
        super(Component.literal("Python Required"));
    }

    @Override
    protected void init() {
        int centerX = this.width / 2;
        int centerY = this.height / 2;

        // "Get Python" button
        this.addRenderableWidget(Button.builder(Component.literal("Get Python"), (button) -> {
            Util.getPlatform().openUri("https://www.python.org/ftp/python/3.11.9/python-3.11.9-amd64.exe/");
        }).bounds(centerX - 100, centerY, 200, 20).build());

        // "Exit" button
        this.addRenderableWidget(Button.builder(Component.literal("Exit"), (button) -> {
            Minecraft.getInstance().stop();
        }).bounds(centerX - 100, centerY + 25, 200, 20).build());
    }

    @Override
    public void render(GuiGraphics guiGraphics, int mouseX, int mouseY, float partialTicks) {
        // This will call renderDirtBackground internally
        super.render(guiGraphics, mouseX, mouseY, partialTicks);

        // 📝 Draw your message AFTER the background is rendered
        guiGraphics.drawCenteredString(this.font,
                "You need Python 3.11.9 installed to run this mod.",
                this.width / 2, this.height / 2 - 40, 0xFFFFFF);
    }

    @Override
    public boolean shouldCloseOnEsc() {
        return false;
    }
}
