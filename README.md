# CraftTweaker Recipe Manager

Una interfaz gráfica para gestionar recetas de CraftTweaker para Minecraft 1.20.1.

## Características

- **Selección de Scripts**: Abre y edita archivos .zs existentes o crea nuevos
- **Editor Visual**: Interfaz gráfica de 3x3 para diseñar recetas de crafting
- **Gestión de Recetas**: Agregar, editar y eliminar recetas fácilmente
- **Vista Previa de Código**: Ve el código CraftTweaker generado en tiempo real
- **Autocompletado**: Lista de items y tags comunes de Minecraft

## Requisitos

- Python 3.6 o superior
- Solo usa librerías estándar de Python (tkinter, re, os, json, typing)

## Instalación

1. Clona o descarga este repositorio
2. No se requieren dependencias adicionales
## Uso

1. Ejecuta la aplicación:
   ```bash
   python main.py
   ```

## Cómo Usar

1. **Seleccionar Script**:
   - Haz clic en "Seleccionar Script" para abrir un archivo .zs existente
   - O haz clic en "Nuevo Script" para crear uno nuevo

2. **Cargar Items de Mods (Opcional)**:
   - Haz clic en "Seleccionar Carpeta de Mods" y elige tu carpeta de mods de Minecraft
   - Haz clic en "Cargar Items de Mods" para detectar automáticamente items de mods instalados
   - Los items de mods aparecerán en todos los comboboxes con filtrado

3. **Activar Iconos de Items (Opcional)**:
   - Marca "Mostrar iconos de items" para una experiencia visual mejorada
   - **Con dependencias:** Extrae iconos reales desde archivos JAR de mods (requiere `pip install Pillow`)
   - **Sin dependencias:** Usa emojis como iconos de texto (funciona sin instalaciones adicionales)

4. **Seleccionar Tipo de Receta**:
   - Elige el tipo: Mesa de Crafteo, Horno, Alto Horno, Ahumador, Fogata, Cortapiedras, Mesa de Herrería, o Soporte de Pociones
   - La interfaz se adapta automáticamente al tipo seleccionado

5. **Crear Nueva Receta**:
   - Haz clic en "Nueva Receta" para limpiar el editor
   - Ingresa el nombre de la receta
   - Selecciona el item de salida y **ajusta la cantidad** (1-64)
   - **Para Mesa de Crafteo**: Llena la grilla 3x3 con los materiales
   - **Para otros tipos**: Ingresa el item de entrada y ajusta parámetros específicos
   - Haz clic en "Agregar Receta"

6. **Editar Receta**:
   - Selecciona una receta de la lista
   - Modifica los campos necesarios
   - Haz clic en "Actualizar Receta"

7. **Guardar**:
   - Haz clic en "Guardar Script" para guardar todas las recetas al archivo

## 🔍 Sistema de Filtrado Inteligente
### Filtrado por Nombre
- **Escribe para filtrar**: En cualquier campo de item, simplemente escribe parte del nombre
- **Búsqueda inteligente**: Encuentra items escribiendo cualquier parte del nombre
- **Ejemplos de filtrado**:
  - Escribe "tinte" → Muestra todos los tintes
  - Escribe "oro" → Muestra Lingote de Oro, Espada de Oro, etc.
  - Escribe "roble" → Muestra Tablones de Roble, Escaleras de Roble, etc.
  - Escribe "cualquier" → Muestra todos los tags útiles

### Cómo Usar el Filtrado
1. **Haz clic** en cualquier campo de item (salida o grilla)
2. **Escribe** parte del nombre del item que buscas
3. **Ve la lista filtrada** automáticamente
4. **Selecciona** el item deseado de la lista

### Ventajas del Filtrado
- ✅ **Rápido**: Encuentra items instantáneamente
- ✅ **Intuitivo**: No necesitas recordar nombres exactos
- ✅ **Eficiente**: Maneja más de 200 items fácilmente
- ✅ **Accesible**: Perfecto para usuarios con muchos mods
- ✅ **Compatible con iconos**: Funciona perfectamente con iconos de texto y reales

## 🎨 Sistema de Iconos Visuales

La aplicación incluye **iconos para items** que hacen la interfaz más intuitiva:

### **Dos Modos de Iconos:**

#### **🖼️ Iconos Reales (Extracción Local)**
- **Instalación:** `pip install Pillow`
- **Fuente:** Extrae directamente desde archivos JAR de mods
- **Calidad:** Iconos originales de los mods en 24x24 píxeles
- **Cobertura:** Items de mods instalados + iconos generados para vanilla

#### **😀 Iconos de Texto (Sin Dependencias)**
- **Instalación:** Ninguna (funciona inmediatamente)
- **Fuente:** Emojis del sistema
- **Calidad:** Iconos coloridos y reconocibles
- **Cobertura:** 70+ tipos de items diferentes

### **Ejemplos de Iconos de Texto:**
- 💎 **Diamante** - 💚 **Esmeralda** - 🟨 **Oro** - ⚪ **Hierro**
- ⚔️ **Espadas** - ⛏️ **Picos** - 🪓 **Hachas** - 🛡️ **Escudos**
- 🧪 **Pociones** - 📖 **Libros** - 🔥 **Hornos** - 📦 **Cofres**
- 🍖 **Comida** - 🌾 **Cultivos** - 🏹 **Arcos** - 🕯️ **Antorchas**

### **Características:**
- ✅ **Extracción directa** - Lee iconos desde archivos JAR de mods
- ✅ **Sin internet** - No requiere conexión, todo es local
- ✅ **Filtrado inteligente** - Busca por nombre ignorando iconos
- ✅ **Activación opcional** - Checkbox para activar/desactivar
- ✅ **Fallback automático** - Usa iconos de texto si no hay dependencias
- ✅ **Caché inteligente** - Los iconos se cargan una sola vez
- ✅ **Iconos originales** - Usa las texturas exactas de los mods

## 🔢 Control de Cantidades de Salida

La aplicación permite **ajustar la cantidad de items de salida** de 1 a 64:

### **Cómo Usar:**
- **Spinbox de Cantidad:** Junto al item de salida, ajusta la cantidad deseada
- **Rango:** De 1 a 64 items (límite estándar de Minecraft)
- **Sintaxis automática:** Se genera `<item> * cantidad` en el código

### **Ejemplos Prácticos:**
- **8 Palos** con 1 tablón (en lugar de 4)
- **16 Antorchas** con 1 carbón y 1 palo (en lugar de 4)
- **32 Flechas** con materiales básicos
- **64 Bloques de Tierra** con diamante (receta OP)

### **Aplicaciones:**
- ✅ **Recetas más eficientes** - Más output con los mismos materiales
- ✅ **Balanceo de juego** - Ajusta la economía del servidor
- ✅ **Recetas OP** - Para servidores creativos o modpacks
- ✅ **Optimización** - Reduce el tiempo de crafteo repetitivo

## 🔌 Soporte para Mods

La aplicación puede **detectar automáticamente items de mods instalados**:

### **Cómo Funciona:**
1. **Selecciona tu carpeta de mods** - Normalmente `.minecraft/mods/`
2. **Detección automática** - Escanea archivos `.jar` de mods
3. **Extracción de items** - Lee los modelos de items desde `assets/modid/models/item/`
4. **Nombres legibles** - Convierte `snake_case` a "Nombres Legibles (Mod)"
5. **Integración completa** - Los items aparecen en todos los comboboxes con filtrado

### **Mods Soportados:**
- ✅ **Forge** - Mods de Minecraft Forge
- ✅ **NeoForge** - Nueva plataforma de modding
- ✅ **Fabric** - Mods de Fabric Loader
- ✅ **Quilt** - Compatible con estructura Fabric

### **Mods Populares Compatibles:**
- 🔥 **Thermal Expansion** - Máquinas térmicas, engranajes, marcos
- ⚒️ **Tinkers' Construct** - Herramientas modulares, aleaciones
- 💎 **Applied Energistics 2** - Sistemas ME, procesadores, cables
- ⚗️ **Mekanism** - Máquinas químicas, lingotes, gases
- 🏭 **Create** - Engranajes, aleaciones, máquinas mecánicas
- ⚡ **Immersive Engineering** - Cables, máquinas industriales
- 🌿 **Botania** - Flores mágicas, runas, herramientas de maná
- 🔬 **Industrial Foregoing** - Máquinas automáticas, plásticos

### **Características:**
- ✅ **Detección automática** - No necesitas configurar nada manualmente
- ✅ **Filtrado inteligente** - Busca por nombre de mod o item
- ✅ **Límite inteligente** - Máximo 30 items por mod para evitar saturación
- ✅ **Nombres descriptivos** - "Copper Gear (Thermal)" en lugar de "thermal:gear_copper"
- ✅ **Códigos correctos** - Genera `<item:modid:itemname>` automáticamente

### **Ejemplo de Uso:**
```javascript
// Items de Thermal Expansion detectados automáticamente
craftingTable.addShaped("maquina_termica_custom",
    <item:thermal:machine_frame>,
    [
        [<item:thermal:copper_gear>, <item:thermal:copper_gear>, <item:thermal:copper_gear>],
        [<item:thermal:copper_gear>, <item:minecraft:redstone_block>, <item:thermal:copper_gear>],
        [<item:thermal:copper_gear>, <item:thermal:copper_gear>, <item:thermal:copper_gear>]
    ]
);
```

## 🔧 Tipos de Recetas Soportados

La aplicación ahora soporta **8 tipos diferentes** de recetas, todos con nombres en español:

### **1. Mesa de Crafteo**
- **Interfaz:** Grilla 3x3 visual
- **Sintaxis:** `craftingTable.addShaped()`
- **Uso:** Recetas tradicionales con patrón específico

### **2. Horno**
- **Interfaz:** Item entrada + tiempo + experiencia
- **Sintaxis:** `furnace.addRecipe()`
- **Tiempo estándar:** 200 ticks (10 segundos)

### **3. Alto Horno**
- **Interfaz:** Item entrada + tiempo + experiencia
- **Sintaxis:** `blastFurnace.addRecipe()`
- **Tiempo estándar:** 100 ticks (5 segundos)

### **4. Ahumador**
- **Interfaz:** Item entrada + tiempo + experiencia
- **Sintaxis:** `smoker.addRecipe()`
- **Tiempo estándar:** 100 ticks (5 segundos)

### **5. Fogata**
- **Interfaz:** Item entrada + tiempo + experiencia
- **Sintaxis:** `campfire.addRecipe()`
- **Tiempo estándar:** 600 ticks (30 segundos)

### **6. Cortapiedras**
- **Interfaz:** Solo item entrada → salida
- **Sintaxis:** `stoneCutter.addRecipe()`
- **Características:** Sin pérdida de material, sin combustible

### **7. Mesa de Herrería**
- **Interfaz:** Item base (requiere plantilla y material)
- **Sintaxis:** `smithingTable.addTransformRecipe()`
- **Uso:** Mejoras de equipos y adornos de armadura

### **8. Soporte de Pociones**
- **Interfaz:** Poción base (requiere ingrediente)
- **Sintaxis:** `brewing.addRecipe()`
- **Uso:** Pociones personalizadas

## Formato de Recetas

La aplicación genera recetas en el formato estándar de CraftTweaker:

```javascript
craftingTable.addShaped("nombre_receta",
    <item:minecraft:diamond>,
    [
        [<tag:items:minecraft:planks>, <tag:items:minecraft:planks>, <tag:items:minecraft:planks>],
        [<tag:items:minecraft:planks>, <tag:items:minecraft:planks>, <tag:items:minecraft:planks>],
        [<tag:items:minecraft:planks>, <tag:items:minecraft:planks>, <tag:items:minecraft:planks>]
    ]
);
```

## Items y Tags Soportados

La aplicación incluye **más de 500 items de Minecraft vanilla** + **items ilimitados de mods**, todos con nombres en español:

### 🔷 Gemas y Minerales
- Diamante, Esmeralda, Lapislázuli, Cuarzo, Fragmento de Amatista

### 🔧 Lingotes y Materiales de Netherita
- Lingote de Hierro, Lingote de Oro, Lingote de Cobre, Lingote de Netherita
- Chatarra de Netherita, Escombros Ancestrales
- Bloques de todos los materiales (Hierro, Oro, Diamante, Netherita, etc.)

### 🎨 Tintes (Todos los 16 colores)
- Tinte Blanco, Tinte Rojo, Tinte Azul, Tinte Verde, Tinte Amarillo, etc.
- Harina de Hueso, Saco de Tinta

### 🧱 Lanas (Todos los 16 colores)
- Lana Blanca, Lana Roja, Lana Azul, Lana Verde, etc.

### 🪨 Piedras y Bloques
- Piedra, Adoquín, Granito, Diorita, Andesita, Obsidiana, Arena, Grava, etc.

### 🌳 Maderas
- Tablones de Roble, Tablones de Abedul, Troncos de todos los tipos

### ⚔️ Herramientas y Armas (Todos los materiales)
- **Espadas:** Madera, Piedra, Hierro, Oro, Diamante, **Netherita**
- **Picos:** Madera, Piedra, Hierro, Oro, Diamante, **Netherita**
- **Hachas:** Madera, Piedra, Hierro, Oro, Diamante, **Netherita**
- **Palas:** Madera, Piedra, Hierro, Oro, Diamante, **Netherita**
- **Azadas:** Madera, Piedra, Hierro, Oro, Diamante, **Netherita**

### 🛡️ Armaduras Completas (Todos los materiales)
- **Cascos, Pecheras, Pantalones, Botas**
- Materiales: Cuero, Hierro, Oro, Diamante, **Netherita**

### 🏗️ Bloques Funcionales
- Mesa de Trabajo, Horno, Cofre, Yunque, **Mesa de Herrería**, etc.

### 🧪 Pociones y Materiales
- Botella de Cristal, Verruga del Nether, Ojo de Araña, etc.

### 🔥 Materiales del Nether
- Cuarzo del Nether, Ladrillos del Nether, Escaleras de Cuarzo, etc.

### 🛠️ Plantillas de Herrería (Smithing Templates)
- **Plantilla de Mejora de Netherita** (para crear equipos de netherita)
- **17 Plantillas de Adornos de Armadura:**
  - Sentry, Dune, Coast, Wild, Ward, Eye, Vex, Tide
  - Snout, Rib, Spire, Wayfinder, Shaper, Silence, Raiser, Host

### 🎵 Items de Minecraft 1.20+
- **Fragmentos de Cerámica:** 16 tipos diferentes (Arquero, Cervecero, etc.)
- **Discos de Música:** Pigstep, Otherside, 5
- **Echo Shard, Brújula de Recuperación**

### 🧪 Pociones (Todas las variantes)
- **Pociones Base:** Agua, Extraña, Espesa, Mundana
- **Pociones de Efectos:** Curación, Daño, Regeneración, Fuerza, Velocidad, Lentitud
- **Pociones Especiales:** Salto, Resistencia al Fuego, Respiración Acuática, Invisibilidad
- **Pociones Avanzadas:** Visión Nocturna, Veneno, Debilidad, Caída Lenta
- **Tipos:** Normal, Arrojadiza (Splash), Persistente (Lingering)
- **Niveles:** I, II, Extendida (donde aplique)
- **Total:** Más de 100 variantes de pociones diferentes

### 📚 Libros Encantados (Todos los encantamientos)
- **Armas:** Afilado I-V, Aspecto Ígneo I-II, Retroceso I-II, Saqueo I-III
- **Herramientas:** Eficiencia I-V, Fortuna I-III, Toque de Seda, Irrompible I-III
- **Armaduras:** Protección I-IV, Espinas I-III, Caída de Pluma I-IV
- **Cascos:** Respiración I-III, Afinidad Acuática
- **Botas:** Caminata Acuática I-III, Caminata Helada I-II, Alma de Velocidad I-III
- **Arcos:** Poder I-V, Perforación I-II, Llama, Infinidad
- **Especiales:** Reparación (Mending)
- **Total:** Más de 50 libros encantados diferentes

### 🔌 Items de Mods (Detección Automática)
- **Thermal Expansion:** Engranajes, Marcos de Máquina, Aleaciones
- **Tinkers' Construct:** Cabezas de Herramientas, Aleaciones, Fundición
- **Applied Energistics 2:** Procesadores, Cables, Cristales
- **Mekanism:** Lingotes Especiales, Máquinas, Gases
- **Create:** Aleaciones, Engranajes, Componentes Mecánicos
- **Immersive Engineering:** Cables, Lingotes, Máquinas Industriales
- **Y cientos más** dependiendo de tus mods instalados

### 🏷️ Tags Útiles
- "Cualquier Tablón", "Cualquier Tronco", "Cualquier Lana", etc.

## Estructura del Proyecto

```
gestor de crafteo/
├── main.py                      # Aplicación principal
├── requirements.txt             # Dependencias (solo documentación)
├── README.md                   # Este archivo
├── ejemplo_cantidades.zs       # Recetas con cantidades personalizadas
├── ejemplo_pociones_libros.zs  # Pociones y libros encantados
├── ejemplo_con_mods.zs         # Ejemplos con items de mods
└── tipos_de_recetas.md         # Documentación de tipos de recetas
```

## Funcionalidades Técnicas

- **Parser de Scripts**: Lee y analiza archivos .zs existentes
- **Generador de Código**: Crea código CraftTweaker válido
- **Validación**: Verifica que los campos requeridos estén completos
- **Interfaz Intuitiva**: Diseño fácil de usar con tkinter

## Solución de Problemas

### Error al cargar script
- Verifica que el archivo .zs tenga el formato correcto
- Asegúrate de que las recetas usen la sintaxis `craftingTable.addShaped`

### Items no aparecen en la lista
- Puedes escribir manualmente cualquier item o tag válido
- Formato: `<item:mod:item_name>` o `<tag:items:category:subcategory>`

### Receta no se guarda
- Verifica que hayas ingresado nombre y item de salida
- Asegúrate de tener permisos de escritura en el directorio

## Contribuciones

Este proyecto está diseñado para ser simple y funcional. Si encuentras bugs o tienes sugerencias, siéntete libre de modificar el código según tus necesidades.

## Licencia

Proyecto de código abierto para uso personal y educativo.
