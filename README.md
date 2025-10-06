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

2. **Seleccionar Tipo de Receta**:
   - Elige el tipo: Mesa de Crafteo, Horno, Alto Horno, Ahumador, Fogata, Cortapiedras, Mesa de Herrería, o Soporte de Pociones
   - La interfaz se adapta automáticamente al tipo seleccionado

3. **Crear Nueva Receta**:
   - Haz clic en "Nueva Receta" para limpiar el editor
   - Ingresa el nombre de la receta
   - Selecciona el item de salida y **ajusta la cantidad** (1-64)
   - **Para Mesa de Crafteo**: Llena la grilla 3x3 con los materiales
   - **Para otros tipos**: Ingresa el item de entrada y ajusta parámetros específicos
   - Haz clic en "Agregar Receta"

4. **Editar Receta**:
   - Selecciona una receta de la lista
   - Modifica los campos necesarios
   - Haz clic en "Actualizar Receta"

5. **Guardar**:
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

La aplicación incluye **más de 500 items** organizados por categorías, todos con nombres en español:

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

### 🏷️ Tags Útiles
- "Cualquier Tablón", "Cualquier Tronco", "Cualquier Lana", etc.

## Estructura del Proyecto

```
gestor de crafteo/
├── main.py              # Aplicación principal
├── requirements.txt     # Dependencias (solo documentación)
└── README.md           # Este archivo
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
