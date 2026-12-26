package com.shahisha.stillground;

import net.fabricmc.fabric.api.creativetab.v1.CreativeModeTabEvents;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.CreativeModeTabs;
import net.minecraft.world.item.Item;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.material.MapColor;

public final class StillgroundBlocks {
    private static final Identifier BEDROLL_ID = Identifier.fromNamespaceAndPath(Stillground.MOD_ID, "bedroll");

    public static final Block BEDROLL = Registry.register(
            BuiltInRegistries.BLOCK,
            BEDROLL_ID,
            new BedrollBlock(BlockBehaviour.Properties.of()
                    .setId(ResourceKey.create(Registries.BLOCK, BEDROLL_ID))
                    .mapColor(MapColor.COLOR_BROWN)
                    .strength(0.2f)
                    .sound(SoundType.WOOL)
                    .noOcclusion()));

    public static final Item BEDROLL_ITEM = Registry.register(
            BuiltInRegistries.ITEM,
            BEDROLL_ID,
            new BlockItem(BEDROLL, new Item.Properties()
                    .setId(ResourceKey.create(Registries.ITEM, BEDROLL_ID))
                    .useBlockDescriptionPrefix()));

    public static void register() {
        CreativeModeTabEvents.modifyOutputEvent(CreativeModeTabs.FUNCTIONAL_BLOCKS)
                .register(tab -> tab.accept(BEDROLL_ITEM));
    }
}
