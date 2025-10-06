# Tipos de Recetas Soportados por CraftTweaker

CraftTweaker **NO solo modifica recetas de mesa de crafteo**. Puede modificar **muchos tipos diferentes** de recetas en Minecraft:

## 🔧 Tipos de Recetas Disponibles

### 1. **Mesa de Crafteo (craftingTable)**
- ✅ **Recetas con forma (Shaped)**: Patrón específico 3x3
- ✅ **Recetas sin forma (Shapeless)**: Items en cualquier orden
- **Ejemplo:**
```javascript
craftingTable.addShaped("diamante_custom", <item:minecraft:diamond>, [
    [<item:minecraft:coal>, <item:minecraft:coal>, <item:minecraft:coal>],
    [<item:minecraft:coal>, <item:minecraft:gold_ingot>, <item:minecraft:coal>],
    [<item:minecraft:coal>, <item:minecraft:coal>, <item:minecraft:coal>]
]);
```

### 2. **Horno (furnace)**
- ✅ **Fundición normal**: Cocina items con carbón/combustible
- ✅ **Tiempo personalizable**: Controla cuánto tarda
- **Ejemplo:**
```javascript
furnace.addRecipe("hierro_rapido", <item:minecraft:iron_ingot>, <item:minecraft:iron_ore>, 0.1, 100);
```

### 3. **Alto Horno (blastFurnace)**
- ✅ **Fundición rápida**: Para minerales y armaduras
- ✅ **2x más rápido** que el horno normal
- **Ejemplo:**
```javascript
blastFurnace.addRecipe("oro_rapido", <item:minecraft:gold_ingot>, <item:minecraft:gold_ore>, 0.2, 50);
```

### 4. **Ahumador (smoker)**
- ✅ **Cocina comida**: Solo para alimentos
- ✅ **2x más rápido** que el horno normal
- **Ejemplo:**
```javascript
smoker.addRecipe("carne_rapida", <item:minecraft:cooked_beef>, <item:minecraft:beef>, 0.3, 50);
```

### 5. **Fogata (campfire)**
- ✅ **Cocina al aire libre**: Sin combustible necesario
- ✅ **Cocción lenta**: Más tiempo pero gratis
- **Ejemplo:**
```javascript
campfire.addRecipe("pescado_fogata", <item:minecraft:cooked_cod>, <item:minecraft:cod>, 0.1, 600);
```

### 6. **Cortapiedras (stoneCutter)**
- ✅ **Corte de bloques**: Convierte bloques de piedra
- ✅ **Sin pérdida**: 1 bloque → 1 resultado
- **Ejemplo:**
```javascript
stoneCutter.addRecipe("ladrillos_custom", <item:minecraft:bricks>, <item:minecraft:clay>);
```

### 7. **Mesa de Herrería (smithing)**
- ✅ **Mejora de equipos**: Diamante → Netherita
- ✅ **Adornos de armadura**: Con plantillas
- **Ejemplo:**
```javascript
smithingTable.addTransformRecipe("netherita_custom", 
    <item:minecraft:netherite_sword>, 
    <item:minecraft:diamond_sword>, 
    <item:minecraft:netherite_upgrade_smithing_template>, 
    <item:minecraft:netherite_ingot>);
```

### 8. **Soporte de Pociones (brewing)**
- ✅ **Pociones personalizadas**: Nuevos efectos
- ✅ **Ingredientes custom**: Usa cualquier item
- **Ejemplo:**
```javascript
brewing.addRecipe(<item:minecraft:potion>.withTag({Potion: "minecraft:healing"}), 
    <item:minecraft:potion>.withTag({Potion: "minecraft:awkward"}), 
    <item:minecraft:glistering_melon_slice>);
```

## 🎯 Otros Tipos Avanzados

### **Recetas de Mods**
CraftTweaker también puede modificar recetas de **mods populares**:
- ✅ **Thermal Expansion**: Máquinas térmicas
- ✅ **Mekanism**: Procesadores químicos
- ✅ **Applied Energistics**: Sistemas de autocrafteo
- ✅ **Tinkers' Construct**: Fundición de metales
- ✅ **Immersive Engineering**: Máquinas industriales

### **Recetas Especiales**
- ✅ **Recetas de comerciante**: Aldeanos
- ✅ **Recetas de loot tables**: Cofres y drops
- ✅ **Recetas de encantamientos**: Mesa de encantamientos
- ✅ **Recetas de reparación**: Yunque

## 🔥 Ejemplos Prácticos

### **Horno Personalizado**
```javascript
// Convertir madera directamente en carbón vegetal (más rápido)
furnace.addRecipe("carbon_rapido", <item:minecraft:charcoal>, <tag:items:minecraft:logs>, 0.2, 50);
```

### **Alto Horno para Comida**
```javascript
// Cocinar carne en alto horno (normalmente no se puede)
blastFurnace.addRecipe("carne_industrial", <item:minecraft:cooked_beef>, <item:minecraft:beef>, 0.5, 25);
```

### **Cortapiedras Avanzado**
```javascript
// Convertir cualquier piedra en adoquín
stoneCutter.addRecipe("adoquin_facil", <item:minecraft:cobblestone>, <tag:items:minecraft:stone_crafting_materials>);
```

### **Mesa de Herrería Custom**
```javascript
// Mejorar herramientas de hierro directamente a netherita (saltando diamante)
smithingTable.addTransformRecipe("hierro_a_netherita", 
    <item:minecraft:netherite_pickaxe>, 
    <item:minecraft:iron_pickaxe>, 
    <item:minecraft:netherite_upgrade_smithing_template>, 
    <item:minecraft:netherite_block>);
```

## 📋 Resumen

**CraftTweaker puede modificar:**
- ✅ Mesa de crafteo (shaped/shapeless)
- ✅ Horno, Alto horno, Ahumador, Fogata
- ✅ Cortapiedras, Mesa de herrería
- ✅ Soporte de pociones
- ✅ Recetas de mods externos
- ✅ Loot tables, comerciantes, encantamientos

**¡Es mucho más poderoso que solo la mesa de crafteo!** 🚀
