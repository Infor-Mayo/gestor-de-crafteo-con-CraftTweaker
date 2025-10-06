// Script de prueba para parsing
craftingTable.addShaped("palos_extra",
    <item:minecraft:stick> * 8,
    [
        [<item:minecraft:air>, <tag:items:minecraft:planks>, <item:minecraft:air>],
        [<item:minecraft:air>, <tag:items:minecraft:planks>, <item:minecraft:air>],
        [<item:minecraft:air>, <item:minecraft:air>, <item:minecraft:air>]
    ]
);

furnace.addRecipe("hierro_triple", <item:minecraft:iron_ingot> * 3, <item:minecraft:iron_ore>, 0.7, 200);

stoneCutter.addRecipe("adoquin_masivo", <item:minecraft:cobblestone> * 8, <item:minecraft:stone>);
