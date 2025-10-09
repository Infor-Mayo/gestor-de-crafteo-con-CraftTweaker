#!/usr/bin/env python3
"""
CraftTweaker Recipe Manager
A GUI application for managing Minecraft CraftTweaker recipes
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import os
import json
import re
import zipfile
from typing import List, Dict, Optional, Tuple
try:
    from PIL import Image, ImageTk
    import requests
    import io
    from urllib.parse import quote
    ICONS_AVAILABLE = True
except ImportError:
    ICONS_AVAILABLE = False
    print("Pillow y/o requests no están instalados. Los iconos estarán deshabilitados.")

class CraftTweakerManager:
    def __init__(self, root):
        self.root = root
        self.root.title("Gestor de Recetas CraftTweaker")
        self.root.geometry("1200x800")
        self.root.minsize(800, 600)
        
        # Variables
        self.current_script_path = tk.StringVar()
        self.script_content = ""
        self.recipes = []
        self.selected_recipe_index = None
        self.mods_folder_path = tk.StringVar()
        self.mod_items = {}  # Dictionary to store mod items
        self.show_icons = tk.BooleanVar(value=False)  # Toggle for showing icons
        self.item_icons = {}  # Cache for item icons
        self.icon_size = (24, 24)  # Size for item icons
        
        # Create the UI
        self.create_widgets()
        self.load_minecraft_items()
        
    def create_widgets(self):
        """Create the main UI components"""
        # Main container
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(3, weight=1)
        
        script_frame = ttk.LabelFrame(main_frame, text="Selección de Script", padding="5")
        script_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        script_frame.columnconfigure(1, weight=1)
        
        ttk.Button(script_frame, text="Seleccionar Script", command=self.select_script).grid(row=0, column=0, padx=(0, 10))
        ttk.Label(script_frame, textvariable=self.current_script_path).grid(row=0, column=1, sticky=(tk.W, tk.E))
        ttk.Button(script_frame, text="Nuevo Script", command=self.new_script).grid(row=0, column=2, padx=(10, 0))
        
        # Mods folder selection
        mods_frame = ttk.LabelFrame(main_frame, text="Carpeta de Mods (Opcional)", padding="5")
        mods_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(5, 0))
        mods_frame.columnconfigure(1, weight=1)
        
        ttk.Button(mods_frame, text="Seleccionar Carpeta de Mods", command=self.select_mods_folder).grid(row=0, column=0, padx=(0, 10))
        ttk.Label(mods_frame, textvariable=self.mods_folder_path).grid(row=0, column=1, sticky=(tk.W, tk.E))
        ttk.Button(mods_frame, text="Cargar Items de Mods", command=self.load_mod_items).grid(row=0, column=2, padx=(10, 0))
        
        # Status label for mod loading
        self.mod_status_var = tk.StringVar(value="No se han cargado mods")
        ttk.Label(mods_frame, textvariable=self.mod_status_var, foreground="blue", font=("TkDefaultFont", 8)).grid(row=1, column=0, columnspan=3, pady=(5, 0))
        
        # Icons toggle
        icons_frame = ttk.Frame(mods_frame)
        icons_frame.grid(row=2, column=0, columnspan=3, pady=(5, 0), sticky=(tk.W))
        ttk.Checkbutton(icons_frame, text="Mostrar iconos de items", variable=self.show_icons, command=self.toggle_icons).pack(side=tk.LEFT)
        ttk.Label(icons_frame, text="(Extrae iconos desde archivos de mods)", foreground="gray", font=("TkDefaultFont", 8)).pack(side=tk.LEFT, padx=(10, 0))
        
        # Left panel - Recipe list
        left_frame = ttk.LabelFrame(main_frame, text="Recetas", padding="5")
        left_frame.grid(row=2, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(0, 5))
        left_frame.columnconfigure(0, weight=1)
        left_frame.rowconfigure(0, weight=1)
        
        # Recipe listbox with scrollbar
        listbox_frame = ttk.Frame(left_frame)
        listbox_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        listbox_frame.columnconfigure(0, weight=1)
        listbox_frame.rowconfigure(0, weight=1)
        
        self.recipe_listbox = tk.Listbox(listbox_frame)
        self.recipe_listbox.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        self.recipe_listbox.bind('<<ListboxSelect>>', self.on_recipe_select)
        
        scrollbar = ttk.Scrollbar(listbox_frame, orient="vertical", command=self.recipe_listbox.yview)
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        self.recipe_listbox.configure(yscrollcommand=scrollbar.set)
        
        # Recipe management buttons
        button_frame = ttk.Frame(left_frame)
        button_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(5, 0))
        
        ttk.Button(button_frame, text="Nueva Receta", command=self.new_recipe).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(button_frame, text="Agregar Receta", command=self.add_recipe).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(button_frame, text="Eliminar Receta", command=self.remove_recipe).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(button_frame, text="Guardar Script", command=self.save_script).pack(side=tk.LEFT)
        
        # Recipe type selection
        type_frame = ttk.Frame(left_frame)
        type_frame.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=(5, 0))
        
        ttk.Label(type_frame, text="Tipo de Receta:").pack(side=tk.LEFT, padx=(0, 5))
        self.recipe_type_var = tk.StringVar(value="Mesa de Crafteo")
        self.recipe_type_combo = ttk.Combobox(type_frame, textvariable=self.recipe_type_var, state="readonly", width=20)
        self.recipe_type_combo['values'] = [
            "Mesa de Crafteo", "Horno", "Alto Horno", "Ahumador", 
            "Fogata", "Cortapiedras", "Mesa de Herrería", "Soporte de Pociones"
        ]
        self.recipe_type_combo.pack(side=tk.LEFT)
        self.recipe_type_combo.bind('<<ComboboxSelected>>', self.on_recipe_type_change)
        
        # Mapping from Spanish names to CraftTweaker names
        self.recipe_type_mapping = {
            "Mesa de Crafteo": "craftingTable",
            "Horno": "furnace",
            "Alto Horno": "blastFurnace",
            "Ahumador": "smoker",
            "Fogata": "campfire",
            "Cortapiedras": "stoneCutter",
            "Mesa de Herrería": "smithingTable",
            "Soporte de Pociones": "brewing"
        }
        
        # Right panel - Recipe editor
        self.create_recipe_editor(main_frame)
        
    def create_recipe_editor(self, parent):
        """Create the recipe editor panel"""
        editor_frame = ttk.LabelFrame(parent, text="Editor de Recetas", padding="5")
        editor_frame.grid(row=2, column=1, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(5, 0))
        editor_frame.columnconfigure(0, weight=1)
        editor_frame.rowconfigure(3, weight=1)
        
        # Recipe name
        name_frame = ttk.Frame(editor_frame)
        name_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        name_frame.columnconfigure(1, weight=1)
        
        ttk.Label(name_frame, text="Nombre de la Receta:").grid(row=0, column=0, padx=(0, 10))
        self.recipe_name_var = tk.StringVar()
        ttk.Entry(name_frame, textvariable=self.recipe_name_var).grid(row=0, column=1, sticky=(tk.W, tk.E))
        
        # Output item
        output_frame = ttk.Frame(editor_frame)
        output_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        output_frame.columnconfigure(1, weight=1)
        
        ttk.Label(output_frame, text="Item de Salida (escribe para filtrar):").grid(row=0, column=0, padx=(0, 10))
        self.output_item_var = tk.StringVar()
        self.output_combo = ttk.Combobox(output_frame, textvariable=self.output_item_var)
        self.output_combo.grid(row=0, column=1, sticky=(tk.W, tk.E))
        # Bind events for filtering
        self.output_combo.bind('<KeyRelease>', lambda e: self.filter_combobox(self.output_combo))
        self.output_combo.bind('<FocusIn>', lambda e: self.on_combobox_focus(self.output_combo))
        
        # Output quantity
        ttk.Label(output_frame, text="Cantidad:").grid(row=0, column=2, padx=(10, 5))
        self.output_quantity_var = tk.StringVar(value="1")
        quantity_spinbox = tk.Spinbox(output_frame, from_=1, to=64, width=5, textvariable=self.output_quantity_var)
        quantity_spinbox.grid(row=0, column=3, padx=(0, 0))
        
        # Recipe pattern frame (will be updated based on recipe type)
        self.pattern_frame = ttk.LabelFrame(editor_frame, text="Patrón de Crafteo (3x3) - Escribe para filtrar", padding="5")
        self.pattern_frame.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # Initialize with crafting table pattern
        self.create_crafting_pattern()
        
        # Input/Output for other recipe types (initially hidden)
        self.simple_frame = ttk.Frame(editor_frame)
        self.simple_frame.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        self.simple_frame.grid_remove()  # Hide initially
        
        # Input item for simple recipes
        input_simple_frame = ttk.Frame(self.simple_frame)
        input_simple_frame.pack(fill=tk.X, pady=(0, 5))
        self.input_label = ttk.Label(input_simple_frame, text="Item de Entrada:")
        self.input_label.pack(side=tk.LEFT, padx=(0, 10))
        self.input_item_var = tk.StringVar()
        self.input_combo = ttk.Combobox(input_simple_frame, textvariable=self.input_item_var)
        self.input_combo.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.input_combo.bind('<KeyRelease>', lambda e: self.filter_combobox(self.input_combo))
        self.input_combo.bind('<FocusIn>', lambda e: self.on_combobox_focus(self.input_combo))
        
        # Cook time for furnace-type recipes
        self.time_simple_frame = ttk.Frame(self.simple_frame)
        self.time_simple_frame.pack(fill=tk.X, pady=(0, 5))
        self.time_label = ttk.Label(self.time_simple_frame, text="Tiempo de Cocción (ticks):")
        self.time_label.pack(side=tk.LEFT, padx=(0, 10))
        self.cook_time_var = tk.StringVar(value="200")
        self.time_entry = ttk.Entry(self.time_simple_frame, textvariable=self.cook_time_var, width=10)
        self.time_entry.pack(side=tk.LEFT)
        
        # Experience for furnace-type recipes
        self.exp_simple_frame = ttk.Frame(self.simple_frame)
        self.exp_simple_frame.pack(fill=tk.X, pady=(0, 5))
        ttk.Label(self.exp_simple_frame, text="Experiencia:").pack(side=tk.LEFT, padx=(0, 10))
        self.experience_var = tk.StringVar(value="0.1")
        ttk.Entry(self.exp_simple_frame, textvariable=self.experience_var, width=10).pack(side=tk.LEFT)
        
        # Info label for recipe type
        self.info_frame = ttk.Frame(self.simple_frame)
        self.info_frame.pack(fill=tk.X, pady=(5, 0))
        self.info_label = ttk.Label(self.info_frame, text="", foreground="blue", font=("TkDefaultFont", 8))
        self.info_label.pack(side=tk.LEFT)
        
        # Generated code preview
        code_frame = ttk.LabelFrame(editor_frame, text="Código Generado", padding="5")
        code_frame.grid(row=3, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        code_frame.columnconfigure(0, weight=1)
        code_frame.rowconfigure(0, weight=1)
        
        self.code_text = scrolledtext.ScrolledText(code_frame, height=10, wrap=tk.WORD)
        self.code_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Update code when fields change
        self.recipe_name_var.trace('w', self.update_code_preview)
        self.output_item_var.trace('w', self.update_code_preview)
        self.output_quantity_var.trace('w', self.update_code_preview)
        self.input_item_var.trace('w', self.update_code_preview)
        self.cook_time_var.trace('w', self.update_code_preview)
        self.experience_var.trace('w', self.update_code_preview)
        for row in self.grid_vars:
            for var in row:
                var.trace('w', self.update_code_preview)
        
        # Action buttons
        action_frame = ttk.Frame(editor_frame)
        action_frame.grid(row=4, column=0, sticky=(tk.W, tk.E), pady=(10, 0))
        
        ttk.Button(action_frame, text="Actualizar Receta", command=self.update_recipe).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(action_frame, text="Limpiar", command=self.clear_editor).pack(side=tk.LEFT)
    
    def create_crafting_pattern(self):
        """Create the 3x3 crafting pattern grid"""
        # Clear existing widgets
        for widget in self.pattern_frame.winfo_children():
            widget.destroy()
            
        self.grid_vars = []
        self.grid_combos = []
        
        for i in range(3):
            row_vars = []
            row_combos = []
            for j in range(3):
                var = tk.StringVar()
                combo = ttk.Combobox(self.pattern_frame, textvariable=var, width=20)
                combo.grid(row=i, column=j, padx=2, pady=2)
                # Bind events for filtering
                combo.bind('<KeyRelease>', lambda e, combo=combo: self.filter_combobox(combo))
                combo.bind('<FocusIn>', lambda e, combo=combo: self.on_combobox_focus(combo))
                row_vars.append(var)
                row_combos.append(combo)
            self.grid_vars.append(row_vars)
            self.grid_combos.append(row_combos)
    
    def on_recipe_type_change(self, event=None):
        """Handle recipe type change"""
        recipe_type_spanish = self.recipe_type_var.get()
        
        if recipe_type_spanish == "Mesa de Crafteo":
            self.pattern_frame.grid()
            self.simple_frame.grid_remove()
            self.pattern_frame.configure(text="Patrón de Crafteo (3x3) - Escribe para filtrar")
        else:
            self.pattern_frame.grid_remove()
            self.simple_frame.grid()
            
            # Update interface based on recipe type
            if recipe_type_spanish in ["Horno", "Alto Horno", "Ahumador", "Fogata"]:
                # Show all fields for furnace-type recipes
                self.input_label.configure(text="Item de Entrada:")
                self.time_simple_frame.pack(fill=tk.X, pady=(0, 5))
                self.exp_simple_frame.pack(fill=tk.X, pady=(0, 5))
                
                # Update info text
                info_texts = {
                    "Horno": "Fundición normal - Tiempo estándar: 200 ticks (10 segundos)",
                    "Alto Horno": "Fundición rápida - Tiempo estándar: 100 ticks (5 segundos)",
                    "Ahumador": "Cocina comida - Tiempo estándar: 100 ticks (5 segundos)",
                    "Fogata": "Cocción lenta - Tiempo estándar: 600 ticks (30 segundos)"
                }
                self.info_label.configure(text=info_texts.get(recipe_type_spanish, ""))
                
            elif recipe_type_spanish == "Cortapiedras":
                # Stone cutter doesn't need time or experience
                self.input_label.configure(text="Bloque de Entrada:")
                self.time_simple_frame.pack_forget()
                self.exp_simple_frame.pack_forget()
                self.info_label.configure(text="Corta bloques sin pérdida de material - No requiere combustible")
                
            elif recipe_type_spanish == "Mesa de Herrería":
                self.input_label.configure(text="Item Base:")
                self.time_simple_frame.pack_forget()
                self.exp_simple_frame.pack_forget()
                self.info_label.configure(text="Mejora equipos - Requiere plantilla y material de mejora")
                
            elif recipe_type_spanish == "Soporte de Pociones":
                self.input_label.configure(text="Poción Base:")
                self.time_simple_frame.pack_forget()
                self.exp_simple_frame.pack_forget()
                self.info_label.configure(text="Crea pociones - Requiere ingrediente específico")
            
        # Update code preview
        self.update_code_preview()
        
    def load_minecraft_items(self):
        """Load common Minecraft items for the comboboxes"""
        # Dictionary mapping Spanish names to Minecraft items/tags
        self.item_mapping = {
            "": "",  # Empty slot
            "Vacío": "",
            
            # Gemas y Minerales
            "Diamante": "<item:minecraft:diamond>",
            "Esmeralda": "<item:minecraft:emerald>",
            "Lapislázuli": "<item:minecraft:lapis_lazuli>",
            "Cuarzo": "<item:minecraft:quartz>",
            "Fragmento de Amatista": "<item:minecraft:amethyst_shard>",
            
            # Lingotes
            "Lingote de Hierro": "<item:minecraft:iron_ingot>",
            "Lingote de Oro": "<item:minecraft:gold_ingot>",
            "Lingote de Cobre": "<item:minecraft:copper_ingot>",
            "Lingote de Netherita": "<item:minecraft:netherite_ingot>",
            "Chatarra de Netherita": "<item:minecraft:netherite_scrap>",
            "Escombros Ancestrales": "<item:minecraft:ancient_debris>",
            "Bloque de Hierro": "<item:minecraft:iron_block>",
            "Bloque de Oro": "<item:minecraft:gold_block>",
            "Bloque de Diamante": "<item:minecraft:diamond_block>",
            "Bloque de Esmeralda": "<item:minecraft:emerald_block>",
            "Bloque de Cobre": "<item:minecraft:copper_block>",
            "Bloque de Carbón": "<item:minecraft:coal_block>",
            "Bloque de Lapislázuli": "<item:minecraft:lapis_block>",
            "Bloque de Redstone": "<item:minecraft:redstone_block>",
            
            # Materiales Básicos
            "Palo": "<item:minecraft:stick>",
            "Carbón": "<item:minecraft:coal>",
            "Carbón Vegetal": "<item:minecraft:charcoal>",
            "Polvo de Redstone": "<item:minecraft:redstone>",
            "Pólvora": "<item:minecraft:gunpowder>",
            "Hilo": "<item:minecraft:string>",
            "Cuero": "<item:minecraft:leather>",
            "Pluma": "<item:minecraft:feather>",
            "Hueso": "<item:minecraft:bone>",
            "Perla de Ender": "<item:minecraft:ender_pearl>",
            "Vara de Blaze": "<item:minecraft:blaze_rod>",
            "Polvo de Blaze": "<item:minecraft:blaze_powder>",
            "Ojo de Ender": "<item:minecraft:ender_eye>",
            "Lágrima de Ghast": "<item:minecraft:ghast_tear>",
            "Crema de Magma": "<item:minecraft:magma_cream>",
            "Azúcar": "<item:minecraft:sugar>",
            "Papel": "<item:minecraft:paper>",
            "Libro": "<item:minecraft:book>",
            "Tinta": "<item:minecraft:ink_sac>",
            "Arcilla": "<item:minecraft:clay_ball>",
            "Ladrillo": "<item:minecraft:brick>",
            "Sílex": "<item:minecraft:flint>",
            
            # Piedras
            "Piedra": "<item:minecraft:stone>",
            "Piedra Labrada": "<item:minecraft:cobblestone>",
            "Adoquín": "<item:minecraft:cobblestone>",
            "Piedra Lisa": "<item:minecraft:smooth_stone>",
            "Granito": "<item:minecraft:granite>",
            "Diorita": "<item:minecraft:diorite>",
            "Andesita": "<item:minecraft:andesite>",
            "Pizarra": "<item:minecraft:deepslate>",
            "Obsidiana": "<item:minecraft:obsidian>",
            "Piedra del End": "<item:minecraft:end_stone>",
            "Netherrack": "<item:minecraft:netherrack>",
            "Arena": "<item:minecraft:sand>",
            "Arena Roja": "<item:minecraft:red_sand>",
            "Grava": "<item:minecraft:gravel>",
            "Tierra": "<item:minecraft:dirt>",
            "Césped": "<item:minecraft:grass_block>",
            "Micelio": "<item:minecraft:mycelium>",
            "Podzol": "<item:minecraft:podzol>",
            
            # Nieve y Hielo
            "Nieve": "<item:minecraft:snow_block>",
            "Bloque de Nieve": "<item:minecraft:snow_block>",
            "Capa de Nieve": "<item:minecraft:snow>",
            "Bola de Nieve": "<item:minecraft:snowball>",
            "Hielo": "<item:minecraft:ice>",
            "Hielo Compacto": "<item:minecraft:packed_ice>",
            "Hielo Azul": "<item:minecraft:blue_ice>",
            "Hielo Escarchado": "<item:minecraft:frosted_ice>",
            
            # Más Bloques Básicos
            "Arcilla": "<item:minecraft:clay>",
            "Bloque de Arcilla": "<item:minecraft:clay>",
            "Terracota": "<item:minecraft:terracotta>",
            "Terracota Blanca": "<item:minecraft:white_terracotta>",
            "Terracota Roja": "<item:minecraft:red_terracotta>",
            "Terracota Azul": "<item:minecraft:blue_terracotta>",
            "Terracota Verde": "<item:minecraft:green_terracotta>",
            "Terracota Amarilla": "<item:minecraft:yellow_terracotta>",
            "Terracota Negra": "<item:minecraft:black_terracotta>",
            "Terracota Gris": "<item:minecraft:gray_terracotta>",
            "Terracota Rosa": "<item:minecraft:pink_terracotta>",
            "Terracota Naranja": "<item:minecraft:orange_terracotta>",
            "Terracota Morada": "<item:minecraft:purple_terracotta>",
            "Terracota Marrón": "<item:minecraft:brown_terracotta>",
            
            # Bloques de Construcción
            "Ladrillo": "<item:minecraft:bricks>",
            "Ladrillos": "<item:minecraft:bricks>",
            "Ladrillos de Piedra": "<item:minecraft:stone_bricks>",
            "Ladrillos de Piedra Agrietados": "<item:minecraft:cracked_stone_bricks>",
            "Ladrillos de Piedra Musgosos": "<item:minecraft:mossy_stone_bricks>",
            "Ladrillos de Piedra Cincelados": "<item:minecraft:chiseled_stone_bricks>",
            "Adoquín Musgoso": "<item:minecraft:mossy_cobblestone>",
            "Piedra Cincelada": "<item:minecraft:chiseled_stone_bricks>",
            
            # Bloques del Nether
            "Ladrillo del Nether": "<item:minecraft:nether_bricks>",
            "Ladrillos del Nether": "<item:minecraft:nether_bricks>",
            "Ladrillos Rojos del Nether": "<item:minecraft:red_nether_bricks>",
            "Cuarzo del Nether": "<item:minecraft:nether_quartz_ore>",
            "Bloque de Cuarzo": "<item:minecraft:quartz_block>",
            "Cuarzo Cincelado": "<item:minecraft:chiseled_quartz_block>",
            "Pilar de Cuarzo": "<item:minecraft:quartz_pillar>",
            "Cuarzo Liso": "<item:minecraft:smooth_quartz>",
            
            # Bloques del End
            "Ladrillos del End": "<item:minecraft:end_stone_bricks>",
            "Purpur": "<item:minecraft:purpur_block>",
            "Bloque de Purpur": "<item:minecraft:purpur_block>",
            "Pilar de Purpur": "<item:minecraft:purpur_pillar>",
            
            # Bloques Diversos
            "Esponja": "<item:minecraft:sponge>",
            "Esponja Húmeda": "<item:minecraft:wet_sponge>",
            "Prismarina": "<item:minecraft:prismarine>",
            "Ladrillos de Prismarina": "<item:minecraft:prismarine_bricks>",
            "Prismarina Oscura": "<item:minecraft:dark_prismarine>",
            "Linterna de Mar": "<item:minecraft:sea_lantern>",
            "Bloque de Magma": "<item:minecraft:magma_block>",
            
            # Maderas Específicas
            "Tablones de Roble": "<item:minecraft:oak_planks>",
            "Tablones de Abedul": "<item:minecraft:birch_planks>",
            "Tablones de Abeto": "<item:minecraft:spruce_planks>",
            "Tablones de Jungla": "<item:minecraft:jungle_planks>",
            "Tablones de Acacia": "<item:minecraft:acacia_planks>",
            "Tablones de Roble Oscuro": "<item:minecraft:dark_oak_planks>",
            "Tablones de Cerezo": "<item:minecraft:cherry_planks>",
            "Tablones de Bambú": "<item:minecraft:bamboo_planks>",
            "Tablones Carmesí": "<item:minecraft:crimson_planks>",
            "Tablones Deformados": "<item:minecraft:warped_planks>",
            
            # Troncos Específicos
            "Tronco de Roble": "<item:minecraft:oak_log>",
            "Tronco de Abedul": "<item:minecraft:birch_log>",
            "Tronco de Abeto": "<item:minecraft:spruce_log>",
            "Tronco de Jungla": "<item:minecraft:jungle_log>",
            "Tronco de Acacia": "<item:minecraft:acacia_log>",
            "Tronco de Roble Oscuro": "<item:minecraft:dark_oak_log>",
            
            # Lanas
            "Lana Blanca": "<item:minecraft:white_wool>",
            "Lana Roja": "<item:minecraft:red_wool>",
            "Lana Azul": "<item:minecraft:blue_wool>",
            "Lana Verde": "<item:minecraft:green_wool>",
            "Lana Amarilla": "<item:minecraft:yellow_wool>",
            "Lana Negra": "<item:minecraft:black_wool>",
            "Lana Gris": "<item:minecraft:gray_wool>",
            "Lana Gris Claro": "<item:minecraft:light_gray_wool>",
            "Lana Rosa": "<item:minecraft:pink_wool>",
            "Lana Naranja": "<item:minecraft:orange_wool>",
            "Lana Magenta": "<item:minecraft:magenta_wool>",
            "Lana Morada": "<item:minecraft:purple_wool>",
            "Lana Azul Claro": "<item:minecraft:light_blue_wool>",
            "Lana Cian": "<item:minecraft:cyan_wool>",
            "Lana Lima": "<item:minecraft:lime_wool>",
            "Lana Marrón": "<item:minecraft:brown_wool>",
            
            # Tintes
            "Tinte Blanco": "<item:minecraft:white_dye>",
            "Tinte Rojo": "<item:minecraft:red_dye>",
            "Tinte Azul": "<item:minecraft:blue_dye>",
            "Tinte Verde": "<item:minecraft:green_dye>",
            "Tinte Amarillo": "<item:minecraft:yellow_dye>",
            "Tinte Negro": "<item:minecraft:black_dye>",
            "Tinte Gris": "<item:minecraft:gray_dye>",
            "Tinte Gris Claro": "<item:minecraft:light_gray_dye>",
            "Tinte Rosa": "<item:minecraft:pink_dye>",
            "Tinte Naranja": "<item:minecraft:orange_dye>",
            "Tinte Magenta": "<item:minecraft:magenta_dye>",
            "Tinte Morado": "<item:minecraft:purple_dye>",
            "Tinte Azul Claro": "<item:minecraft:light_blue_dye>",
            "Tinte Cian": "<item:minecraft:cyan_dye>",
            "Tinte Lima": "<item:minecraft:lime_dye>",
            "Tinte Marrón": "<item:minecraft:brown_dye>",
            "Harina de Hueso": "<item:minecraft:bone_meal>",
            "Saco de Tinta": "<item:minecraft:ink_sac>",
            
            # Cristales y Vidrios
            "Vidrio": "<item:minecraft:glass>",
            "Cristal": "<item:minecraft:glass>",
            "Panel de Vidrio": "<item:minecraft:glass_pane>",
            
            # Comida
            "Trigo": "<item:minecraft:wheat>",
            "Semillas de Trigo": "<item:minecraft:wheat_seeds>",
            "Pan": "<item:minecraft:bread>",
            "Manzana": "<item:minecraft:apple>",
            "Manzana Dorada": "<item:minecraft:golden_apple>",
            "Zanahoria": "<item:minecraft:carrot>",
            "Zanahoria Dorada": "<item:minecraft:golden_carrot>",
            "Papa": "<item:minecraft:potato>",
            "Papa Cocida": "<item:minecraft:baked_potato>",
            "Remolacha": "<item:minecraft:beetroot>",
            "Semillas de Remolacha": "<item:minecraft:beetroot_seeds>",
            "Caña de Azúcar": "<item:minecraft:sugar_cane>",
            "Cacao": "<item:minecraft:cocoa_beans>",
            "Melón": "<item:minecraft:melon_slice>",
            "Sandía": "<item:minecraft:melon_slice>",
            "Calabaza": "<item:minecraft:pumpkin>",
            "Semillas de Calabaza": "<item:minecraft:pumpkin_seeds>",
            "Semillas de Melón": "<item:minecraft:melon_seeds>",
            "Carne Cruda": "<item:minecraft:beef>",
            "Carne Cocida": "<item:minecraft:cooked_beef>",
            "Cerdo Crudo": "<item:minecraft:porkchop>",
            "Cerdo Cocido": "<item:minecraft:cooked_porkchop>",
            "Pollo Crudo": "<item:minecraft:chicken>",
            "Pollo Cocido": "<item:minecraft:cooked_chicken>",
            "Cordero Crudo": "<item:minecraft:mutton>",
            "Cordero Cocido": "<item:minecraft:cooked_mutton>",
            "Conejo Crudo": "<item:minecraft:rabbit>",
            "Conejo Cocido": "<item:minecraft:cooked_rabbit>",
            "Pescado Crudo": "<item:minecraft:cod>",
            "Pescado Cocido": "<item:minecraft:cooked_cod>",
            "Salmón Crudo": "<item:minecraft:salmon>",
            "Salmón Cocido": "<item:minecraft:cooked_salmon>",
            "Huevo": "<item:minecraft:egg>",
            "Leche": "<item:minecraft:milk_bucket>",
            
            # Herramientas y Armas
            "Espada de Madera": "<item:minecraft:wooden_sword>",
            "Espada de Piedra": "<item:minecraft:stone_sword>",
            "Espada de Hierro": "<item:minecraft:iron_sword>",
            "Espada de Oro": "<item:minecraft:golden_sword>",
            "Espada de Diamante": "<item:minecraft:diamond_sword>",
            "Espada de Netherita": "<item:minecraft:netherite_sword>",
            "Pico de Madera": "<item:minecraft:wooden_pickaxe>",
            "Pico de Piedra": "<item:minecraft:stone_pickaxe>",
            "Pico de Hierro": "<item:minecraft:iron_pickaxe>",
            "Pico de Diamante": "<item:minecraft:diamond_pickaxe>",
            "Pico de Netherita": "<item:minecraft:netherite_pickaxe>",
            "Hacha de Madera": "<item:minecraft:wooden_axe>",
            "Hacha de Piedra": "<item:minecraft:stone_axe>",
            "Hacha de Hierro": "<item:minecraft:iron_axe>",
            "Hacha de Oro": "<item:minecraft:golden_axe>",
            "Hacha de Diamante": "<item:minecraft:diamond_axe>",
            "Hacha de Netherita": "<item:minecraft:netherite_axe>",
            "Pala de Madera": "<item:minecraft:wooden_shovel>",
            "Pala de Piedra": "<item:minecraft:stone_shovel>",
            "Pala de Hierro": "<item:minecraft:iron_shovel>",
            "Pala de Oro": "<item:minecraft:golden_shovel>",
            "Pala de Diamante": "<item:minecraft:diamond_shovel>",
            "Pala de Netherita": "<item:minecraft:netherite_shovel>",
            "Azada de Madera": "<item:minecraft:wooden_hoe>",
            "Azada de Piedra": "<item:minecraft:stone_hoe>",
            "Azada de Hierro": "<item:minecraft:iron_hoe>",
            "Azada de Oro": "<item:minecraft:golden_hoe>",
            "Azada de Diamante": "<item:minecraft:diamond_hoe>",
            "Azada de Netherita": "<item:minecraft:netherite_hoe>",
            
            # Armaduras
            "Casco de Cuero": "<item:minecraft:leather_helmet>",
            "Pechera de Cuero": "<item:minecraft:leather_chestplate>",
            "Pantalones de Cuero": "<item:minecraft:leather_leggings>",
            "Botas de Cuero": "<item:minecraft:leather_boots>",
            "Casco de Hierro": "<item:minecraft:iron_helmet>",
            "Pechera de Hierro": "<item:minecraft:iron_chestplate>",
            "Pantalones de Hierro": "<item:minecraft:iron_leggings>",
            "Botas de Hierro": "<item:minecraft:iron_boots>",
            "Casco de Oro": "<item:minecraft:golden_helmet>",
            "Pechera de Oro": "<item:minecraft:golden_chestplate>",
            "Pantalones de Oro": "<item:minecraft:golden_leggings>",
            "Botas de Oro": "<item:minecraft:golden_boots>",
            "Casco de Diamante": "<item:minecraft:diamond_helmet>",
            "Pechera de Diamante": "<item:minecraft:diamond_chestplate>",
            "Pantalones de Diamante": "<item:minecraft:diamond_leggings>",
            "Botas de Diamante": "<item:minecraft:diamond_boots>",
            "Casco de Netherita": "<item:minecraft:netherite_helmet>",
            "Pechera de Netherita": "<item:minecraft:netherite_chestplate>",
            "Pantalones de Netherita": "<item:minecraft:netherite_leggings>",
            "Botas de Netherita": "<item:minecraft:netherite_boots>",
            
            # Iluminación
            "Antorcha": "<item:minecraft:torch>",
            "Antorcha de Redstone": "<item:minecraft:redstone_torch>",
            "Antorcha de Alma": "<item:minecraft:soul_torch>",
            "Linterna": "<item:minecraft:lantern>",
            "Linterna de Alma": "<item:minecraft:soul_lantern>",
            "Piedra Luminosa": "<item:minecraft:glowstone>",
            "Polvo de Piedra Luminosa": "<item:minecraft:glowstone_dust>",
            "Lámpara de Redstone": "<item:minecraft:redstone_lamp>",
            "Bloque de Luz": "<item:minecraft:light>",
            
            # Bloques Decorativos y Escaleras
            "Escaleras de Roble": "<item:minecraft:oak_stairs>",
            "Escaleras de Abedul": "<item:minecraft:birch_stairs>",
            "Escaleras de Abeto": "<item:minecraft:spruce_stairs>",
            "Escaleras de Jungla": "<item:minecraft:jungle_stairs>",
            "Escaleras de Acacia": "<item:minecraft:acacia_stairs>",
            "Escaleras de Roble Oscuro": "<item:minecraft:dark_oak_stairs>",
            "Escaleras de Piedra": "<item:minecraft:stone_stairs>",
            "Escaleras de Adoquín": "<item:minecraft:cobblestone_stairs>",
            "Escaleras de Ladrillo": "<item:minecraft:brick_stairs>",
            "Escaleras de Ladrillos de Piedra": "<item:minecraft:stone_brick_stairs>",
            "Escaleras de Cuarzo": "<item:minecraft:quartz_stairs>",
            "Escaleras de Prismarina": "<item:minecraft:prismarine_stairs>",
            
            # Losas
            "Losa de Roble": "<item:minecraft:oak_slab>",
            "Losa de Abedul": "<item:minecraft:birch_slab>",
            "Losa de Abeto": "<item:minecraft:spruce_slab>",
            "Losa de Jungla": "<item:minecraft:jungle_slab>",
            "Losa de Acacia": "<item:minecraft:acacia_slab>",
            "Losa de Roble Oscuro": "<item:minecraft:dark_oak_slab>",
            "Losa de Piedra": "<item:minecraft:stone_slab>",
            "Losa de Adoquín": "<item:minecraft:cobblestone_slab>",
            "Losa de Ladrillo": "<item:minecraft:brick_slab>",
            "Losa de Ladrillos de Piedra": "<item:minecraft:stone_brick_slab>",
            "Losa de Cuarzo": "<item:minecraft:quartz_slab>",
            "Losa de Prismarina": "<item:minecraft:prismarine_slab>",
            
            # Vallas y Puertas
            "Valla de Roble": "<item:minecraft:oak_fence>",
            "Valla de Abedul": "<item:minecraft:birch_fence>",
            "Valla de Abeto": "<item:minecraft:spruce_fence>",
            "Valla de Jungla": "<item:minecraft:jungle_fence>",
            "Valla de Acacia": "<item:minecraft:acacia_fence>",
            "Valla de Roble Oscuro": "<item:minecraft:dark_oak_fence>",
            "Puerta de Roble": "<item:minecraft:oak_door>",
            "Puerta de Abedul": "<item:minecraft:birch_door>",
            "Puerta de Abeto": "<item:minecraft:spruce_door>",
            "Puerta de Jungla": "<item:minecraft:jungle_door>",
            "Puerta de Acacia": "<item:minecraft:acacia_door>",
            "Puerta de Roble Oscuro": "<item:minecraft:dark_oak_door>",
            "Puerta de Hierro": "<item:minecraft:iron_door>",
            "Trampilla de Roble": "<item:minecraft:oak_trapdoor>",
            "Trampilla de Abedul": "<item:minecraft:birch_trapdoor>",
            "Trampilla de Abeto": "<item:minecraft:spruce_trapdoor>",
            "Trampilla de Jungla": "<item:minecraft:jungle_trapdoor>",
            "Trampilla de Acacia": "<item:minecraft:acacia_trapdoor>",
            "Trampilla de Roble Oscuro": "<item:minecraft:dark_oak_trapdoor>",
            "Trampilla de Hierro": "<item:minecraft:iron_trapdoor>",
            "Compuerta de Roble": "<item:minecraft:oak_fence_gate>",
            "Compuerta de Abedul": "<item:minecraft:birch_fence_gate>",
            "Compuerta de Abeto": "<item:minecraft:spruce_fence_gate>",
            "Compuerta de Jungla": "<item:minecraft:jungle_fence_gate>",
            "Compuerta de Acacia": "<item:minecraft:acacia_fence_gate>",
            "Compuerta de Roble Oscuro": "<item:minecraft:dark_oak_fence_gate>",
            
            # Bloques Funcionales
            "Mesa de Trabajo": "<item:minecraft:crafting_table>",
            "Horno": "<item:minecraft:furnace>",
            "Cofre": "<item:minecraft:chest>",
            "Cofre Ender": "<item:minecraft:ender_chest>",
            "Yunque": "<item:minecraft:anvil>",
            "Mesa de Encantamientos": "<item:minecraft:enchanting_table>",
            "Estantería": "<item:minecraft:bookshelf>",
            "Soporte para Pociones": "<item:minecraft:brewing_stand>",
            "Caldero": "<item:minecraft:cauldron>",
            "Tolva": "<item:minecraft:hopper>",
            "Dispensador": "<item:minecraft:dispenser>",
            "Dropper": "<item:minecraft:dropper>",
            "Pistón": "<item:minecraft:piston>",
            "Pistón Pegajoso": "<item:minecraft:sticky_piston>",
            "Repetidor": "<item:minecraft:repeater>",
            "Comparador": "<item:minecraft:comparator>",
            "Palanca": "<item:minecraft:lever>",
            "Botón de Piedra": "<item:minecraft:stone_button>",
            "Botón de Madera": "<item:minecraft:oak_button>",
            "Placa de Presión de Piedra": "<item:minecraft:stone_pressure_plate>",
            "Placa de Presión de Madera": "<item:minecraft:oak_pressure_plate>",
            
            # Pociones y Materiales de Pociones
            "Botella de Cristal": "<item:minecraft:glass_bottle>",
            "Botella de Agua": "<item:minecraft:potion>",
            "Verruga del Nether": "<item:minecraft:nether_wart>",
            "Araña Fermentada": "<item:minecraft:fermented_spider_eye>",
            "Ojo de Araña": "<item:minecraft:spider_eye>",
            "Melón Reluciente": "<item:minecraft:glistering_melon_slice>",
            "Zanahoria Dorada": "<item:minecraft:golden_carrot>",
            
            # Materiales del Nether
            "Cuarzo del Nether": "<item:minecraft:nether_quartz>",
            "Bloque de Cuarzo": "<item:minecraft:quartz_block>",
            "Escaleras de Cuarzo": "<item:minecraft:quartz_stairs>",
            "Losa de Cuarzo": "<item:minecraft:quartz_slab>",
            "Ladrillo del Nether": "<item:minecraft:nether_brick>",
            "Bloque de Ladrillos del Nether": "<item:minecraft:nether_bricks>",
            "Escaleras de Ladrillo del Nether": "<item:minecraft:nether_brick_stairs>",
            "Losa de Ladrillo del Nether": "<item:minecraft:nether_brick_slab>",
            "Valla de Ladrillo del Nether": "<item:minecraft:nether_brick_fence>",
            
            # Plantillas de Herrería (Smithing Templates)
            "Plantilla de Mejora de Netherita": "<item:minecraft:netherite_upgrade_smithing_template>",
            "Plantilla de Armadura de Sentry": "<item:minecraft:sentry_armor_trim_smithing_template>",
            "Plantilla de Armadura de Dune": "<item:minecraft:dune_armor_trim_smithing_template>",
            "Plantilla de Armadura de Coast": "<item:minecraft:coast_armor_trim_smithing_template>",
            "Plantilla de Armadura de Wild": "<item:minecraft:wild_armor_trim_smithing_template>",
            "Plantilla de Armadura de Ward": "<item:minecraft:ward_armor_trim_smithing_template>",
            "Plantilla de Armadura de Eye": "<item:minecraft:eye_armor_trim_smithing_template>",
            "Plantilla de Armadura de Vex": "<item:minecraft:vex_armor_trim_smithing_template>",
            "Plantilla de Armadura de Tide": "<item:minecraft:tide_armor_trim_smithing_template>",
            "Plantilla de Armadura de Snout": "<item:minecraft:snout_armor_trim_smithing_template>",
            "Plantilla de Armadura de Rib": "<item:minecraft:rib_armor_trim_smithing_template>",
            "Plantilla de Armadura de Spire": "<item:minecraft:spire_armor_trim_smithing_template>",
            "Plantilla de Armadura de Wayfinder": "<item:minecraft:wayfinder_armor_trim_smithing_template>",
            "Plantilla de Armadura de Shaper": "<item:minecraft:shaper_armor_trim_smithing_template>",
            "Plantilla de Armadura de Silence": "<item:minecraft:silence_armor_trim_smithing_template>",
            "Plantilla de Armadura de Raiser": "<item:minecraft:raiser_armor_trim_smithing_template>",
            "Plantilla de Armadura de Host": "<item:minecraft:host_armor_trim_smithing_template>",
            
            # Materiales Adicionales
            "Mesa de Herrería": "<item:minecraft:smithing_table>",
            "Bloque de Netherita": "<item:minecraft:netherite_block>",
            
            # Items de 1.20+
            "Fragmento de Cerámica": "<item:minecraft:pottery_shard_archer>",
            "Fragmento de Cerámica de Arquero": "<item:minecraft:pottery_shard_archer>",
            "Fragmento de Cerámica de Armas": "<item:minecraft:pottery_shard_arms_up>",
            "Fragmento de Cerámica de Hoja": "<item:minecraft:pottery_shard_blade>",
            "Fragmento de Cerámica de Cervecero": "<item:minecraft:pottery_shard_brewer>",
            "Fragmento de Cerámica de Quemadura": "<item:minecraft:pottery_shard_burn>",
            "Fragmento de Cerámica de Peligro": "<item:minecraft:pottery_shard_danger>",
            "Fragmento de Cerámica de Explorador": "<item:minecraft:pottery_shard_explorer>",
            "Fragmento de Cerámica de Amigo": "<item:minecraft:pottery_shard_friend>",
            "Fragmento de Cerámica de Corazón": "<item:minecraft:pottery_shard_heart>",
            "Fragmento de Cerámica de Desolación": "<item:minecraft:pottery_shard_heartbreak>",
            "Fragmento de Cerámica de Aullido": "<item:minecraft:pottery_shard_howl>",
            "Fragmento de Cerámica de Minero": "<item:minecraft:pottery_shard_miner>",
            "Fragmento de Cerámica de Luto": "<item:minecraft:pottery_shard_mourner>",
            "Fragmentilla de Cerámica de Abundancia": "<item:minecraft:pottery_shard_plenty>",
            "Fragmento de Cerámica de Premio": "<item:minecraft:pottery_shard_prize>",
            "Fragmento de Cerámica de Cráneo": "<item:minecraft:pottery_shard_skull>",
            "Plantilla de Música": "<item:minecraft:music_disc_5>",
            "Disco de Música Pigstep": "<item:minecraft:music_disc_pigstep>",
            "Disco de Música Otherside": "<item:minecraft:music_disc_otherside>",
            "Eco Shard": "<item:minecraft:echo_shard>",
            "Brújula de Recuperación": "<item:minecraft:recovery_compass>",
            
            # Pociones (Todas las variantes)
            "Poción de Agua": "<item:minecraft:potion>",
            "Poción Extraña": "<item:minecraft:potion>.withTag({Potion: \"minecraft:awkward\"})",
            "Poción Espesa": "<item:minecraft:potion>.withTag({Potion: \"minecraft:thick\"})",
            "Poción Mundana": "<item:minecraft:potion>.withTag({Potion: \"minecraft:mundane\"})",
            
            # Pociones de Curación
            "Poción de Curación": "<item:minecraft:potion>.withTag({Potion: \"minecraft:healing\"})",
            "Poción de Curación II": "<item:minecraft:potion>.withTag({Potion: \"minecraft:strong_healing\"})",
            "Poción Arrojadiza de Curación": "<item:minecraft:splash_potion>.withTag({Potion: \"minecraft:healing\"})",
            "Poción Arrojadiza de Curación II": "<item:minecraft:splash_potion>.withTag({Potion: \"minecraft:strong_healing\"})",
            "Poción Persistente de Curación": "<item:minecraft:lingering_potion>.withTag({Potion: \"minecraft:healing\"})",
            "Poción Persistente de Curación II": "<item:minecraft:lingering_potion>.withTag({Potion: \"minecraft:strong_healing\"})",
            
            # Pociones de Daño
            "Poción de Daño": "<item:minecraft:potion>.withTag({Potion: \"minecraft:harming\"})",
            "Poción de Daño II": "<item:minecraft:potion>.withTag({Potion: \"minecraft:strong_harming\"})",
            "Poción Arrojadiza de Daño": "<item:minecraft:splash_potion>.withTag({Potion: \"minecraft:harming\"})",
            "Poción Arrojadiza de Daño II": "<item:minecraft:splash_potion>.withTag({Potion: \"minecraft:strong_harming\"})",
            "Poción Persistente de Daño": "<item:minecraft:lingering_potion>.withTag({Potion: \"minecraft:harming\"})",
            "Poción Persistente de Daño II": "<item:minecraft:lingering_potion>.withTag({Potion: \"minecraft:strong_harming\"})",
            
            # Pociones de Regeneración
            "Poción de Regeneración": "<item:minecraft:potion>.withTag({Potion: \"minecraft:regeneration\"})",
            "Poción de Regeneración II": "<item:minecraft:potion>.withTag({Potion: \"minecraft:strong_regeneration\"})",
            "Poción de Regeneración Extendida": "<item:minecraft:potion>.withTag({Potion: \"minecraft:long_regeneration\"})",
            "Poción Arrojadiza de Regeneración": "<item:minecraft:splash_potion>.withTag({Potion: \"minecraft:regeneration\"})",
            "Poción Arrojadiza de Regeneración II": "<item:minecraft:splash_potion>.withTag({Potion: \"minecraft:strong_regeneration\"})",
            "Poción Persistente de Regeneración": "<item:minecraft:lingering_potion>.withTag({Potion: \"minecraft:regeneration\"})",
            
            # Pociones de Fuerza
            "Poción de Fuerza": "<item:minecraft:potion>.withTag({Potion: \"minecraft:strength\"})",
            "Poción de Fuerza II": "<item:minecraft:potion>.withTag({Potion: \"minecraft:strong_strength\"})",
            "Poción de Fuerza Extendida": "<item:minecraft:potion>.withTag({Potion: \"minecraft:long_strength\"})",
            "Poción Arrojadiza de Fuerza": "<item:minecraft:splash_potion>.withTag({Potion: \"minecraft:strength\"})",
            "Poción Arrojadiza de Fuerza II": "<item:minecraft:splash_potion>.withTag({Potion: \"minecraft:strong_strength\"})",
            "Poción Persistente de Fuerza": "<item:minecraft:lingering_potion>.withTag({Potion: \"minecraft:strength\"})",
            
            # Pociones de Velocidad
            "Poción de Velocidad": "<item:minecraft:potion>.withTag({Potion: \"minecraft:swiftness\"})",
            "Poción de Velocidad II": "<item:minecraft:potion>.withTag({Potion: \"minecraft:strong_swiftness\"})",
            "Poción de Velocidad Extendida": "<item:minecraft:potion>.withTag({Potion: \"minecraft:long_swiftness\"})",
            "Poción Arrojadiza de Velocidad": "<item:minecraft:splash_potion>.withTag({Potion: \"minecraft:swiftness\"})",
            "Poción Arrojadiza de Velocidad II": "<item:minecraft:splash_potion>.withTag({Potion: \"minecraft:strong_swiftness\"})",
            "Poción Persistente de Velocidad": "<item:minecraft:lingering_potion>.withTag({Potion: \"minecraft:swiftness\"})",
            
            # Pociones de Lentitud
            "Poción de Lentitud": "<item:minecraft:potion>.withTag({Potion: \"minecraft:slowness\"})",
            "Poción de Lentitud II": "<item:minecraft:potion>.withTag({Potion: \"minecraft:strong_slowness\"})",
            "Poción de Lentitud Extendida": "<item:minecraft:potion>.withTag({Potion: \"minecraft:long_slowness\"})",
            "Poción Arrojadiza de Lentitud": "<item:minecraft:splash_potion>.withTag({Potion: \"minecraft:slowness\"})",
            "Poción Arrojadiza de Lentitud II": "<item:minecraft:splash_potion>.withTag({Potion: \"minecraft:strong_slowness\"})",
            "Poción Persistente de Lentitud": "<item:minecraft:lingering_potion>.withTag({Potion: \"minecraft:slowness\"})",
            
            # Pociones de Salto
            "Poción de Salto": "<item:minecraft:potion>.withTag({Potion: \"minecraft:leaping\"})",
            "Poción de Salto II": "<item:minecraft:potion>.withTag({Potion: \"minecraft:strong_leaping\"})",
            "Poción de Salto Extendida": "<item:minecraft:potion>.withTag({Potion: \"minecraft:long_leaping\"})",
            "Poción Arrojadiza de Salto": "<item:minecraft:splash_potion>.withTag({Potion: \"minecraft:leaping\"})",
            "Poción Arrojadiza de Salto II": "<item:minecraft:splash_potion>.withTag({Potion: \"minecraft:strong_leaping\"})",
            "Poción Persistente de Salto": "<item:minecraft:lingering_potion>.withTag({Potion: \"minecraft:leaping\"})",
            
            # Pociones de Resistencia al Fuego
            "Poción de Resistencia al Fuego": "<item:minecraft:potion>.withTag({Potion: \"minecraft:fire_resistance\"})",
            "Poción de Resistencia al Fuego Extendida": "<item:minecraft:potion>.withTag({Potion: \"minecraft:long_fire_resistance\"})",
            "Poción Arrojadiza de Resistencia al Fuego": "<item:minecraft:splash_potion>.withTag({Potion: \"minecraft:fire_resistance\"})",
            "Poción Persistente de Resistencia al Fuego": "<item:minecraft:lingering_potion>.withTag({Potion: \"minecraft:fire_resistance\"})",
            
            # Pociones de Respiración Acuática
            "Poción de Respiración Acuática": "<item:minecraft:potion>.withTag({Potion: \"minecraft:water_breathing\"})",
            "Poción de Respiración Acuática Extendida": "<item:minecraft:potion>.withTag({Potion: \"minecraft:long_water_breathing\"})",
            "Poción Arrojadiza de Respiración Acuática": "<item:minecraft:splash_potion>.withTag({Potion: \"minecraft:water_breathing\"})",
            "Poción Persistente de Respiración Acuática": "<item:minecraft:lingering_potion>.withTag({Potion: \"minecraft:water_breathing\"})",
            
            # Pociones de Invisibilidad
            "Poción de Invisibilidad": "<item:minecraft:potion>.withTag({Potion: \"minecraft:invisibility\"})",
            "Poción de Invisibilidad Extendida": "<item:minecraft:potion>.withTag({Potion: \"minecraft:long_invisibility\"})",
            "Poción Arrojadiza de Invisibilidad": "<item:minecraft:splash_potion>.withTag({Potion: \"minecraft:invisibility\"})",
            "Poción Persistente de Invisibilidad": "<item:minecraft:lingering_potion>.withTag({Potion: \"minecraft:invisibility\"})",
            
            # Pociones de Visión Nocturna
            "Poción de Visión Nocturna": "<item:minecraft:potion>.withTag({Potion: \"minecraft:night_vision\"})",
            "Poción de Visión Nocturna Extendida": "<item:minecraft:potion>.withTag({Potion: \"minecraft:long_night_vision\"})",
            "Poción Arrojadiza de Visión Nocturna": "<item:minecraft:splash_potion>.withTag({Potion: \"minecraft:night_vision\"})",
            "Poción Persistente de Visión Nocturna": "<item:minecraft:lingering_potion>.withTag({Potion: \"minecraft:night_vision\"})",
            
            # Pociones de Veneno
            "Poción de Veneno": "<item:minecraft:potion>.withTag({Potion: \"minecraft:poison\"})",
            "Poción de Veneno II": "<item:minecraft:potion>.withTag({Potion: \"minecraft:strong_poison\"})",
            "Poción de Veneno Extendida": "<item:minecraft:potion>.withTag({Potion: \"minecraft:long_poison\"})",
            "Poción Arrojadiza de Veneno": "<item:minecraft:splash_potion>.withTag({Potion: \"minecraft:poison\"})",
            "Poción Arrojadiza de Veneno II": "<item:minecraft:splash_potion>.withTag({Potion: \"minecraft:strong_poison\"})",
            "Poción Persistente de Veneno": "<item:minecraft:lingering_potion>.withTag({Potion: \"minecraft:poison\"})",
            
            # Pociones de Debilidad
            "Poción de Debilidad": "<item:minecraft:potion>.withTag({Potion: \"minecraft:weakness\"})",
            "Poción de Debilidad Extendida": "<item:minecraft:potion>.withTag({Potion: \"minecraft:long_weakness\"})",
            "Poción Arrojadiza de Debilidad": "<item:minecraft:splash_potion>.withTag({Potion: \"minecraft:weakness\"})",
            "Poción Persistente de Debilidad": "<item:minecraft:lingering_potion>.withTag({Potion: \"minecraft:weakness\"})",
            
            # Pociones de Caída Lenta
            "Poción de Caída Lenta": "<item:minecraft:potion>.withTag({Potion: \"minecraft:slow_falling\"})",
            "Poción de Caída Lenta Extendida": "<item:minecraft:potion>.withTag({Potion: \"minecraft:long_slow_falling\"})",
            "Poción Arrojadiza de Caída Lenta": "<item:minecraft:splash_potion>.withTag({Potion: \"minecraft:slow_falling\"})",
            "Poción Persistente de Caída Lenta": "<item:minecraft:lingering_potion>.withTag({Potion: \"minecraft:slow_falling\"})",
            
            # Pociones de Suerte (Solo con comandos/mods)
            "Poción de Suerte": "<item:minecraft:potion>.withTag({Potion: \"minecraft:luck\"})",
            "Poción de Mala Suerte": "<item:minecraft:potion>.withTag({Potion: \"minecraft:unluck\"})",
            
            # Libros Encantados (Encantamientos más comunes)
            "Libro Encantado (Protección I)": "<item:minecraft:enchanted_book>.withTag({StoredEnchantments: [{id: \"minecraft:protection\", lvl: 1s}]})",
            "Libro Encantado (Protección II)": "<item:minecraft:enchanted_book>.withTag({StoredEnchantments: [{id: \"minecraft:protection\", lvl: 2s}]})",
            "Libro Encantado (Protección III)": "<item:minecraft:enchanted_book>.withTag({StoredEnchantments: [{id: \"minecraft:protection\", lvl: 3s}]})",
            "Libro Encantado (Protección IV)": "<item:minecraft:enchanted_book>.withTag({StoredEnchantments: [{id: \"minecraft:protection\", lvl: 4s}]})",
            
            "Libro Encantado (Afilado I)": "<item:minecraft:enchanted_book>.withTag({StoredEnchantments: [{id: \"minecraft:sharpness\", lvl: 1s}]})",
            "Libro Encantado (Afilado II)": "<item:minecraft:enchanted_book>.withTag({StoredEnchantments: [{id: \"minecraft:sharpness\", lvl: 2s}]})",
            "Libro Encantado (Afilado III)": "<item:minecraft:enchanted_book>.withTag({StoredEnchantments: [{id: \"minecraft:sharpness\", lvl: 3s}]})",
            "Libro Encantado (Afilado IV)": "<item:minecraft:enchanted_book>.withTag({StoredEnchantments: [{id: \"minecraft:sharpness\", lvl: 4s}]})",
            "Libro Encantado (Afilado V)": "<item:minecraft:enchanted_book>.withTag({StoredEnchantments: [{id: \"minecraft:sharpness\", lvl: 5s}]})",
            
            "Libro Encantado (Eficiencia I)": "<item:minecraft:enchanted_book>.withTag({StoredEnchantments: [{id: \"minecraft:efficiency\", lvl: 1s}]})",
            "Libro Encantado (Eficiencia II)": "<item:minecraft:enchanted_book>.withTag({StoredEnchantments: [{id: \"minecraft:efficiency\", lvl: 2s}]})",
            "Libro Encantado (Eficiencia III)": "<item:minecraft:enchanted_book>.withTag({StoredEnchantments: [{id: \"minecraft:efficiency\", lvl: 3s}]})",
            "Libro Encantado (Eficiencia IV)": "<item:minecraft:enchanted_book>.withTag({StoredEnchantments: [{id: \"minecraft:efficiency\", lvl: 4s}]})",
            "Libro Encantado (Eficiencia V)": "<item:minecraft:enchanted_book>.withTag({StoredEnchantments: [{id: \"minecraft:efficiency\", lvl: 5s}]})",
            
            "Libro Encantado (Fortuna I)": "<item:minecraft:enchanted_book>.withTag({StoredEnchantments: [{id: \"minecraft:fortune\", lvl: 1s}]})",
            "Libro Encantado (Fortuna II)": "<item:minecraft:enchanted_book>.withTag({StoredEnchantments: [{id: \"minecraft:fortune\", lvl: 2s}]})",
            "Libro Encantado (Fortuna III)": "<item:minecraft:enchanted_book>.withTag({StoredEnchantments: [{id: \"minecraft:fortune\", lvl: 3s}]})",
            
            "Libro Encantado (Toque de Seda)": "<item:minecraft:enchanted_book>.withTag({StoredEnchantments: [{id: \"minecraft:silk_touch\", lvl: 1s}]})",
            
            "Libro Encantado (Irrompible I)": "<item:minecraft:enchanted_book>.withTag({StoredEnchantments: [{id: \"minecraft:unbreaking\", lvl: 1s}]})",
            "Libro Encantado (Irrompible II)": "<item:minecraft:enchanted_book>.withTag({StoredEnchantments: [{id: \"minecraft:unbreaking\", lvl: 2s}]})",
            "Libro Encantado (Irrompible III)": "<item:minecraft:enchanted_book>.withTag({StoredEnchantments: [{id: \"minecraft:unbreaking\", lvl: 3s}]})",
            
            "Libro Encantado (Reparación)": "<item:minecraft:enchanted_book>.withTag({StoredEnchantments: [{id: \"minecraft:mending\", lvl: 1s}]})",
            
            "Libro Encantado (Aspecto Ígneo I)": "<item:minecraft:enchanted_book>.withTag({StoredEnchantments: [{id: \"minecraft:fire_aspect\", lvl: 1s}]})",
            "Libro Encantado (Aspecto Ígneo II)": "<item:minecraft:enchanted_book>.withTag({StoredEnchantments: [{id: \"minecraft:fire_aspect\", lvl: 2s}]})",
            
            "Libro Encantado (Retroceso I)": "<item:minecraft:enchanted_book>.withTag({StoredEnchantments: [{id: \"minecraft:knockback\", lvl: 1s}]})",
            "Libro Encantado (Retroceso II)": "<item:minecraft:enchanted_book>.withTag({StoredEnchantments: [{id: \"minecraft:knockback\", lvl: 2s}]})",
            
            "Libro Encantado (Saqueo I)": "<item:minecraft:enchanted_book>.withTag({StoredEnchantments: [{id: \"minecraft:looting\", lvl: 1s}]})",
            "Libro Encantado (Saqueo II)": "<item:minecraft:enchanted_book>.withTag({StoredEnchantments: [{id: \"minecraft:looting\", lvl: 2s}]})",
            "Libro Encantado (Saqueo III)": "<item:minecraft:enchanted_book>.withTag({StoredEnchantments: [{id: \"minecraft:looting\", lvl: 3s}]})",
            
            "Libro Encantado (Poder I)": "<item:minecraft:enchanted_book>.withTag({StoredEnchantments: [{id: \"minecraft:power\", lvl: 1s}]})",
            "Libro Encantado (Poder II)": "<item:minecraft:enchanted_book>.withTag({StoredEnchantments: [{id: \"minecraft:power\", lvl: 2s}]})",
            "Libro Encantado (Poder III)": "<item:minecraft:enchanted_book>.withTag({StoredEnchantments: [{id: \"minecraft:power\", lvl: 3s}]})",
            "Libro Encantado (Poder IV)": "<item:minecraft:enchanted_book>.withTag({StoredEnchantments: [{id: \"minecraft:power\", lvl: 4s}]})",
            "Libro Encantado (Poder V)": "<item:minecraft:enchanted_book>.withTag({StoredEnchantments: [{id: \"minecraft:power\", lvl: 5s}]})",
            
            "Libro Encantado (Perforación I)": "<item:minecraft:enchanted_book>.withTag({StoredEnchantments: [{id: \"minecraft:punch\", lvl: 1s}]})",
            "Libro Encantado (Perforación II)": "<item:minecraft:enchanted_book>.withTag({StoredEnchantments: [{id: \"minecraft:punch\", lvl: 2s}]})",
            
            "Libro Encantado (Llama)": "<item:minecraft:enchanted_book>.withTag({StoredEnchantments: [{id: \"minecraft:flame\", lvl: 1s}]})",
            "Libro Encantado (Infinidad)": "<item:minecraft:enchanted_book>.withTag({StoredEnchantments: [{id: \"minecraft:infinity\", lvl: 1s}]})",
            
            "Libro Encantado (Respiración I)": "<item:minecraft:enchanted_book>.withTag({StoredEnchantments: [{id: \"minecraft:respiration\", lvl: 1s}]})",
            "Libro Encantado (Respiración II)": "<item:minecraft:enchanted_book>.withTag({StoredEnchantments: [{id: \"minecraft:respiration\", lvl: 2s}]})",
            "Libro Encantado (Respiración III)": "<item:minecraft:enchanted_book>.withTag({StoredEnchantments: [{id: \"minecraft:respiration\", lvl: 3s}]})",
            
            "Libro Encantado (Afinidad Acuática)": "<item:minecraft:enchanted_book>.withTag({StoredEnchantments: [{id: \"minecraft:aqua_affinity\", lvl: 1s}]})",
            
            "Libro Encantado (Espinas I)": "<item:minecraft:enchanted_book>.withTag({StoredEnchantments: [{id: \"minecraft:thorns\", lvl: 1s}]})",
            "Libro Encantado (Espinas II)": "<item:minecraft:enchanted_book>.withTag({StoredEnchantments: [{id: \"minecraft:thorns\", lvl: 2s}]})",
            "Libro Encantado (Espinas III)": "<item:minecraft:enchanted_book>.withTag({StoredEnchantments: [{id: \"minecraft:thorns\", lvl: 3s}]})",
            
            "Libro Encantado (Caída de Pluma I)": "<item:minecraft:enchanted_book>.withTag({StoredEnchantments: [{id: \"minecraft:feather_falling\", lvl: 1s}]})",
            "Libro Encantado (Caída de Pluma II)": "<item:minecraft:enchanted_book>.withTag({StoredEnchantments: [{id: \"minecraft:feather_falling\", lvl: 2s}]})",
            "Libro Encantado (Caída de Pluma III)": "<item:minecraft:enchanted_book>.withTag({StoredEnchantments: [{id: \"minecraft:feather_falling\", lvl: 3s}]})",
            "Libro Encantado (Caída de Pluma IV)": "<item:minecraft:enchanted_book>.withTag({StoredEnchantments: [{id: \"minecraft:feather_falling\", lvl: 4s}]})",
            
            "Libro Encantado (Caminata Acuática I)": "<item:minecraft:enchanted_book>.withTag({StoredEnchantments: [{id: \"minecraft:depth_strider\", lvl: 1s}]})",
            "Libro Encantado (Caminata Acuática II)": "<item:minecraft:enchanted_book>.withTag({StoredEnchantments: [{id: \"minecraft:depth_strider\", lvl: 2s}]})",
            "Libro Encantado (Caminata Acuática III)": "<item:minecraft:enchanted_book>.withTag({StoredEnchantments: [{id: \"minecraft:depth_strider\", lvl: 3s}]})",
            
            "Libro Encantado (Caminata Helada I)": "<item:minecraft:enchanted_book>.withTag({StoredEnchantments: [{id: \"minecraft:frost_walker\", lvl: 1s}]})",
            "Libro Encantado (Caminata Helada II)": "<item:minecraft:enchanted_book>.withTag({StoredEnchantments: [{id: \"minecraft:frost_walker\", lvl: 2s}]})",
            
            "Libro Encantado (Alma de Velocidad I)": "<item:minecraft:enchanted_book>.withTag({StoredEnchantments: [{id: \"minecraft:soul_speed\", lvl: 1s}]})",
            "Libro Encantado (Alma de Velocidad II)": "<item:minecraft:enchanted_book>.withTag({StoredEnchantments: [{id: \"minecraft:soul_speed\", lvl: 2s}]})",
            "Libro Encantado (Alma de Velocidad III)": "<item:minecraft:enchanted_book>.withTag({StoredEnchantments: [{id: \"minecraft:soul_speed\", lvl: 3s}]})",
            
            # Tags Útiles (con nombres descriptivos)
            "Cualquier Tablón": "<tag:items:minecraft:planks>",
            "Cualquier Tronco": "<tag:items:minecraft:logs>",
            "Cualquier Lana": "<tag:items:minecraft:wool>",
            "Materiales de Piedra": "<tag:items:minecraft:stone_crafting_materials>",
            "Cualquier Lingote de Hierro": "<tag:items:forge:ingots/iron>",
            "Cualquier Lingote de Oro": "<tag:items:forge:ingots/gold>",
            "Cualquier Diamante": "<tag:items:forge:gems/diamond>",
            "Cualquier Carbón": "<tag:items:forge:coal>",
            "Cualquier Madera": "<tag:items:minecraft:logs_that_burn>",
            "Flores": "<tag:items:minecraft:flowers>",
            "Semillas": "<tag:items:minecraft:seeds>",
            "Peces": "<tag:items:minecraft:fishes>",
            "Herramientas": "<tag:items:minecraft:tools>",
            "Armaduras": "<tag:items:minecraft:armor>",
        }
        
        # Create list of display names (Spanish names)
        display_names = list(self.item_mapping.keys())
        
        # Set items for output combo (exclude empty)
        self.output_combo['values'] = [name for name in display_names if name not in ["", "Vacío"]]
        
        # Set items for grid combos (include empty)
        for row in self.grid_combos:
            for combo in row:
                combo['values'] = display_names
                
        # Store original values for filtering
        self.all_display_names = display_names
        self.output_display_names = [name for name in display_names if name not in ["", "Vacío"]]
    
    def filter_combobox(self, combo):
        """Filter combobox values based on typed text"""
        typed_text = combo.get().lower()
        
        # Remove emoji from search text if present
        if typed_text and any(char in typed_text for char in "💎💚🟨⚪⚫🔴🔵🟫⬜💧🔥⚔️⛏️🪓🔨🏹➡️🛡️👕⛑️👢🍖🍞🍎🥕🌾🌱🥚🥛🧪📖📄🗺️🧭🕐🕯️📦🛏️🚪🪜🚧🔮🪞🔔🎵💿🖼️🏳️❄️🧊🏖️🪨⬛🔳💥🟢🟣🌀⭐❤️🦴🎣💺⛵🛒🛤️🔧🔄⚖️🎚️🔘📋"):
            # Extract just the item name part after the emoji
            parts = typed_text.split(' ', 1)
            if len(parts) > 1:
                typed_text = parts[1]
        
        # Determine which list to use based on the combo
        if combo == self.output_combo:
            all_values = self.output_display_names
        else:
            all_values = self.all_display_names
        
        if typed_text == "":
            # Show all values if nothing is typed
            filtered_values = all_values
        else:
            # Filter values that contain the typed text (search in clean item names)
            filtered_values = []
            for item in all_values:
                # Extract clean name for searching (remove emoji if present)
                clean_name = item
                if any(char in item for char in "💎💚🟨⚪⚫🔴🔵🟫⬜💧🔥⚔️⛏️🪓🔨🏹➡️🛡️👕⛑️👢🍖🍞🍎🥕🌾🌱🥚🥛🧪📖📄🗺️🧭🕐🕯️📦🛏️🚪🪜🚧🔮🪞🔔🎵💿🖼️🏳️❄️🧊🏖️🪨⬛🔳💥🟢🟣🌀⭐❤️🦴🎣💺⛵🛒🛤️🔧🔄⚖️🎚️🔘📋"):
                    parts = item.split(' ', 1)
                    if len(parts) > 1:
                        clean_name = parts[1]
                
                if typed_text in clean_name.lower():
                    filtered_values.append(item)
        
        # Update combobox values
        combo['values'] = filtered_values
        
        # Keep the dropdown open if there are matches
        if filtered_values and typed_text:
            combo.event_generate('<Down>')
    
    def on_combobox_focus(self, combo):
        """Reset combobox values when focused"""
        if combo == self.output_combo:
            combo['values'] = self.output_display_names
        else:
            combo['values'] = self.all_display_names
    
    def select_script(self):
        """Select a CraftTweaker script file"""
        file_path = filedialog.askopenfilename(
            title="Seleccionar Script de CraftTweaker",
            filetypes=[("Archivos ZenScript", "*.zs"), ("Todos los archivos", "*.*")]
        )
        
        if file_path:
            self.current_script_path.set(file_path)
            self.load_script()
    
    def new_script(self):
        """Create a new script file"""
        file_path = filedialog.asksaveasfilename(
            title="Crear Nuevo Script de CraftTweaker",
            defaultextension=".zs",
            filetypes=[("Archivos ZenScript", "*.zs"), ("Todos los archivos", "*.*")]
        )
        
        if file_path:
            # Create empty script file
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write("// CraftTweaker Script\n// Generated by CraftTweaker Recipe Manager\n\n")
            
            self.current_script_path.set(file_path)
            self.script_content = ""
            self.recipes = []
            self.update_recipe_list()
    
    def select_mods_folder(self):
        """Select the mods folder"""
        folder_path = filedialog.askdirectory(
            title="Seleccionar Carpeta de Mods",
            initialdir=os.path.expanduser("~")
        )
        
        if folder_path:
            self.mods_folder_path.set(folder_path)
            self.mod_status_var.set(f"Carpeta seleccionada: {os.path.basename(folder_path)}")
    
    def load_mod_items(self):
        """Load items from installed mods"""
        mods_path = self.mods_folder_path.get()
        if not mods_path or not os.path.exists(mods_path):
            messagebox.showwarning("Advertencia", "Por favor selecciona una carpeta de mods válida")
            return
        
        try:
            self.mod_status_var.set("Cargando items de mods...")
            self.root.update()
            
            mod_items_found = 0
            mods_processed = 0
            debug_info = []
            
            # Look for .jar files in the mods folder
            jar_files = [f for f in os.listdir(mods_path) if f.endswith('.jar')]
            debug_info.append(f"Encontrados {len(jar_files)} archivos .jar")
            
            for filename in jar_files:
                jar_path = os.path.join(mods_path, filename)
                mod_name = os.path.splitext(filename)[0]
                
                try:
                    self.mod_status_var.set(f"Procesando: {mod_name}...")
                    self.root.update()
                    
                    items = self.extract_items_from_mod(jar_path, mod_name)
                    if items:
                        self.mod_items.update(items)
                        mod_items_found += len(items)
                        debug_info.append(f"{mod_name}: {len(items)} items")
                    else:
                        debug_info.append(f"{mod_name}: 0 items")
                    mods_processed += 1
                except Exception as e:
                    debug_info.append(f"{mod_name}: ERROR - {str(e)}")
                    continue
            
            # Update the item mapping with mod items
            self.item_mapping.update(self.mod_items)
            
            # Update all comboboxes
            self.update_all_comboboxes()
            
            # Show detailed results
            if mod_items_found > 0:
                self.mod_status_var.set(f"✅ {mod_items_found} items cargados de {mods_processed} mods")
                messagebox.showinfo("Éxito", f"Se cargaron {mod_items_found} items de {mods_processed} mods\n\nDetalles:\n" + "\n".join(debug_info[:10]))
            else:
                # If no items found, offer to load example mod items
                self.mod_status_var.set("⚠️ No se encontraron items")
                result = messagebox.askyesno("Sin items", f"No se pudieron extraer items automáticamente.\n\nDetalles:\n" + "\n".join(debug_info[:5]) + "\n\n¿Quieres cargar items de ejemplo de mods populares?")
                if result:
                    self.load_example_mod_items()
                    self.mod_status_var.set("✅ Items de ejemplo cargados")
            
        except Exception as e:
            self.mod_status_var.set("❌ Error al cargar mods")
            messagebox.showerror("Error", f"Error al cargar items de mods: {str(e)}")
    
    def extract_items_from_mod(self, jar_path, mod_name):
        """Extract item information from a mod JAR file"""
        items = {}
        debug_info = []
        
        try:
            with zipfile.ZipFile(jar_path, 'r') as jar:
                # Look for common item definition files
                item_files = []
                all_files = [f.filename for f in jar.filelist]
                
                debug_info.append(f"Total files in JAR: {len(all_files)}")
                
                # Check for different mod loader formats and structures
                for file_info in jar.filelist:
                    filename = file_info.filename.lower()
                    
                    # Multiple patterns to catch different mod structures
                    if (('assets/' in filename and '/models/item/' in filename and filename.endswith('.json')) or
                        ('data/' in filename and '/recipes/' in filename and filename.endswith('.json')) or
                        ('assets/' in filename and '/textures/item/' in filename and filename.endswith('.png'))):
                        item_files.append(file_info.filename)
                
                debug_info.append(f"Item-related files found: {len(item_files)}")
                
                # Extract mod ID from different sources
                mod_id = None
                
                # Try to get mod ID from assets folder
                for file_path in item_files:
                    if 'assets/' in file_path:
                        parts = file_path.split('/')
                        if len(parts) >= 2 and parts[0] == 'assets':
                            mod_id = parts[1]
                            break
                
                # Try to get mod ID from META-INF/mods.toml (Forge)
                if not mod_id:
                    try:
                        if 'META-INF/mods.toml' in all_files:
                            toml_content = jar.read('META-INF/mods.toml').decode('utf-8')
                            # Simple regex to find modId
                            import re
                            match = re.search(r'modId\s*=\s*["\']([^"\']+)["\']', toml_content)
                            if match:
                                mod_id = match.group(1)
                    except:
                        pass
                
                # Try to get mod ID from fabric.mod.json (Fabric)
                if not mod_id:
                    try:
                        if 'fabric.mod.json' in all_files:
                            fabric_content = jar.read('fabric.mod.json').decode('utf-8')
                            fabric_data = json.loads(fabric_content)
                            mod_id = fabric_data.get('id', None)
                    except:
                        pass
                
                # Try to get mod ID from mcmod.info (Legacy Forge)
                if not mod_id:
                    try:
                        if 'mcmod.info' in all_files:
                            mcmod_content = jar.read('mcmod.info').decode('utf-8')
                            mcmod_data = json.loads(mcmod_content)
                            if isinstance(mcmod_data, list) and len(mcmod_data) > 0:
                                mod_id = mcmod_data[0].get('modid', None)
                    except:
                        pass
                
                # Fallback: guess from filename
                if not mod_id:
                    mod_id = mod_name.lower().replace(' ', '').replace('-', '').replace('_', '')
                    # Remove version numbers
                    mod_id = re.sub(r'[\d.]+', '', mod_id)[:20]
                
                debug_info.append(f"Detected mod ID: {mod_id}")
                
                # Process item files - focus on models/item/ for actual items
                model_files = [f for f in item_files if '/models/item/' in f and f.endswith('.json')]
                debug_info.append(f"Item model files: {len(model_files)}")
                
                # If no model files, try texture files as fallback
                if not model_files:
                    texture_files = [f for f in item_files if '/textures/item/' in f and f.endswith('.png')]
                    model_files = texture_files[:30]  # Limit to avoid overwhelming
                    debug_info.append(f"Using texture files as fallback: {len(model_files)}")
                
                # Process files (limit to avoid overwhelming)
                processed = 0
                for item_file in model_files[:50]:  # Increased limit
                    try:
                        item_name = os.path.splitext(os.path.basename(item_file))[0]
                        
                        # Skip common non-item files
                        if item_name in ['block', 'fluid', 'entity', 'gui', 'particle']:
                            continue
                        
                        # Create a readable Spanish name
                        display_name = self.create_display_name(item_name, mod_name)
                        
                        # Create the CraftTweaker item code
                        item_code = f"<item:{mod_id}:{item_name}>"
                        
                        items[display_name] = item_code
                        processed += 1
                        
                    except Exception as e:
                        continue
                
                debug_info.append(f"Successfully processed: {processed} items")
                
        except Exception as e:
            debug_info.append(f"Error reading JAR: {str(e)}")
            print(f"Error reading JAR {jar_path}: {e}")
            print("Debug info:", debug_info)
        
        return items
    
    def create_display_name(self, item_name, mod_name):
        """Create a user-friendly display name for mod items"""
        # Convert snake_case or camelCase to readable format
        name = item_name.replace('_', ' ').replace('-', ' ')
        
        # Split camelCase
        import re
        name = re.sub(r'([a-z])([A-Z])', r'\1 \2', name)
        
        # Capitalize each word
        name = ' '.join(word.capitalize() for word in name.split())
        
        # Add mod name prefix (shortened)
        mod_short = mod_name[:15] if len(mod_name) > 15 else mod_name
        return f"{name} ({mod_short})"
    
    def update_all_comboboxes(self):
        """Update all comboboxes with new items"""
        # Get all items including mod items
        all_items = list(self.item_mapping.keys())
        
        # If icons are enabled, create display names with icons
        if self.show_icons.get() and self.item_icons:
            display_items = []
            for item_name in all_items:
                if item_name and item_name != "Vacío" and item_name in self.item_icons:
                    # For real icons (PhotoImage), just use the name since tkinter combobox can't display images
                    # We'll need a different approach for real icons
                    if isinstance(self.item_icons[item_name], str):  # Text icon (emoji)
                        display_name = f"{self.item_icons[item_name]} {item_name}"
                    else:  # Real icon (PhotoImage) - just use name for now
                        display_name = f"🖼️ {item_name}"
                    display_items.append(display_name)
                else:
                    display_items.append(item_name)
            all_items = display_items
        
        # Update output combo
        if hasattr(self, 'output_combo'):
            self.output_combo['values'] = all_items
        
        # Update input combo
        if hasattr(self, 'input_combo'):
            self.input_combo['values'] = all_items
        
        # Update grid combos
        if hasattr(self, 'grid_combos'):
            for row in self.grid_combos:
                for combo in row:
                    combo['values'] = all_items
        
        # Store for filtering
        self.all_display_names = all_items
        self.output_display_names = [name for name in all_items if name not in ["", "Vacío"]]
    
    def load_example_mod_items(self):
        """Load example items from popular mods"""
        example_items = {
            # Thermal Expansion
            "Copper Gear (Thermal)": "<item:thermal:gear_copper>",
            "Machine Frame (Thermal)": "<item:thermal:machine_frame>",
            "Copper Ingot (Thermal)": "<item:thermal:copper_ingot>",
            "Tin Ingot (Thermal)": "<item:thermal:tin_ingot>",
            "Silver Ingot (Thermal)": "<item:thermal:silver_ingot>",
            "Lead Ingot (Thermal)": "<item:thermal:lead_ingot>",
            "Nickel Ingot (Thermal)": "<item:thermal:nickel_ingot>",
            "Redstone Furnace (Thermal)": "<item:thermal:machine_furnace>",
            
            # Tinkers' Construct
            "Cobalt Ingot (Tinkers)": "<item:tconstruct:cobalt_ingot>",
            "Ardite Ingot (Tinkers)": "<item:tconstruct:ardite_ingot>",
            "Manyullyn Ingot (Tinkers)": "<item:tconstruct:manyullyn_ingot>",
            "Tool Rod (Tinkers)": "<item:tconstruct:tool_rod>",
            "Pickaxe Head (Tinkers)": "<item:tconstruct:pickaxe_head>",
            "Smeltery Controller (Tinkers)": "<item:tconstruct:smeltery_controller>",
            
            # Applied Energistics 2
            "ME Controller (AE2)": "<item:appliedenergistics2:controller>",
            "ME Drive (AE2)": "<item:appliedenergistics2:drive>",
            "Logic Processor (AE2)": "<item:appliedenergistics2:logic_processor>",
            "Calculation Processor (AE2)": "<item:appliedenergistics2:calculation_processor>",
            "Engineering Processor (AE2)": "<item:appliedenergistics2:engineering_processor>",
            "Silicon (AE2)": "<item:appliedenergistics2:silicon>",
            "Fluix Crystal (AE2)": "<item:appliedenergistics2:fluix_crystal>",
            
            # Mekanism
            "Osmium Ingot (Mekanism)": "<item:mekanism:ingot_osmium>",
            "Steel Ingot (Mekanism)": "<item:mekanism:ingot_steel>",
            "Enriched Iron (Mekanism)": "<item:mekanism:enriched_iron>",
            "Basic Control Circuit (Mekanism)": "<item:mekanism:basic_control_circuit>",
            "Metallurgic Infuser (Mekanism)": "<item:mekanism:metallurgic_infuser>",
            
            # Create
            "Andesite Alloy (Create)": "<item:create:andesite_alloy>",
            "Brass Ingot (Create)": "<item:create:brass_ingot>",
            "Cogwheel (Create)": "<item:create:cogwheel>",
            "Large Cogwheel (Create)": "<item:create:large_cogwheel>",
            "Shaft (Create)": "<item:create:shaft>",
            "Mechanical Crafter (Create)": "<item:create:mechanical_crafter>",
            
            # Immersive Engineering
            "Copper Wire (IE)": "<item:immersiveengineering:wire_copper>",
            "Steel Ingot (IE)": "<item:immersiveengineering:ingot_steel>",
            "Component Iron (IE)": "<item:immersiveengineering:component_iron>",
            "Component Steel (IE)": "<item:immersiveengineering:component_steel>",
            "Treated Wood Planks (IE)": "<item:immersiveengineering:treated_wood_horizontal>",
            
            # Industrial Foregoing
            "Plastic (IF)": "<item:industrialforegoing:plastic>",
            "Machine Frame (IF)": "<item:industrialforegoing:machine_frame_pity>",
            "Pink Slime (IF)": "<item:industrialforegoing:pink_slime>",
            
            # Botania
            "Livingwood (Botania)": "<item:botania:livingwood>",
            "Livingrock (Botania)": "<item:botania:livingrock>",
            "Mana Pearl (Botania)": "<item:botania:mana_pearl>",
            "Mana Diamond (Botania)": "<item:botania:mana_diamond>",
            "Manasteel Ingot (Botania)": "<item:botania:manasteel_ingot>",
            
            # Ender IO
            "Dark Steel Ingot (EIO)": "<item:enderio:dark_steel_ingot>",
            "Electrical Steel Ingot (EIO)": "<item:enderio:electrical_steel_ingot>",
            "Energetic Alloy Ingot (EIO)": "<item:enderio:energetic_alloy_ingot>",
            "Vibrant Alloy Ingot (EIO)": "<item:enderio:vibrant_alloy_ingot>",
            
            # Actually Additions
            "Black Quartz (AA)": "<item:actuallyadditions:black_quartz>",
            "Restonia Crystal (AA)": "<item:actuallyadditions:restonia_crystal>",
            "Palis Crystal (AA)": "<item:actuallyadditions:palis_crystal>",
            
            # JEI/REI (common utility mods)
            "JEI Bookmark (JEI)": "<item:jei:bookmark>",
        }
        
        # Add example items to mod_items
        self.mod_items.update(example_items)
        self.item_mapping.update(example_items)
        
        # Update all comboboxes
        self.update_all_comboboxes()
        
        messagebox.showinfo("Items de Ejemplo", f"Se cargaron {len(example_items)} items de ejemplo de mods populares:\n\n• Thermal Expansion\n• Tinkers' Construct\n• Applied Energistics 2\n• Mekanism\n• Create\n• Immersive Engineering\n• Y más...")
    
    def toggle_icons(self):
        """Toggle icon display in comboboxes"""
        if not ICONS_AVAILABLE:
            messagebox.showwarning("Dependencias Faltantes", 
                                 "Para extraer iconos desde archivos de mods necesitas instalar:\n\n" +
                                 "pip install Pillow\n\n" +
                                 "Por ahora se usarán iconos de texto como alternativa.")
            self.show_icons.set(False)
            self.load_text_icons()
            return
            
        if self.show_icons.get():
            self.load_icons_for_items()
        else:
            # Clear icons from comboboxes
            self.update_all_comboboxes()
    
    def load_icons_for_items(self):
        """Load icons for all items from mod files and built-in sources"""
        try:
            result = messagebox.askyesno("Cargando Iconos", "Se extraerán los iconos de items desde los archivos JAR de los mods.\n\nEsto puede tomar unos momentos dependiendo de la cantidad de mods.\n\n¿Continuar?")
            if not result:
                self.show_icons.set(False)
                return
            
            loaded_count = 0
            
            # First, try to load icons from mod JAR files if mods folder is selected
            if self.mods_folder_path.get():
                loaded_count += self.load_icons_from_mods()
            
            # Then load built-in vanilla icons (embedded or generated)
            loaded_count += self.load_builtin_vanilla_icons()
            
            self.update_all_comboboxes()
            
            # Show preview window with loaded icons
            if loaded_count > 0:
                self.show_icons_preview(loaded_count)
            else:
                messagebox.showinfo("Sin Iconos", "No se pudieron extraer iconos de los mods.\nVerifica que la carpeta de mods contenga archivos .jar válidos.")
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar iconos: {str(e)}")
            self.show_icons.set(False)
    
    def show_icons_preview(self, loaded_count):
        """Show a preview window with loaded icons"""
        try:
            preview_window = tk.Toplevel(self.root)
            preview_window.title("Vista Previa de Iconos Cargados")
            preview_window.geometry("600x400")
            
            # Main frame with scrollbar
            main_frame = ttk.Frame(preview_window)
            main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
            
            # Info label
            info_label = ttk.Label(main_frame, text=f"Se cargaron {loaded_count} iconos exitosamente:")
            info_label.pack(pady=(0, 10))
            
            # Scrollable frame for icons
            canvas = tk.Canvas(main_frame)
            scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=canvas.yview)
            scrollable_frame = ttk.Frame(canvas)
            
            scrollable_frame.bind(
                "<Configure>",
                lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
            )
            
            canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
            canvas.configure(yscrollcommand=scrollbar.set)
            
            # Display icons in a grid
            row = 0
            col = 0
            max_cols = 4
            
            for item_name, icon in list(self.item_icons.items())[:20]:  # Show first 20 icons
                if isinstance(icon, str):  # Text icon
                    icon_label = ttk.Label(scrollable_frame, text=f"{icon} {item_name[:20]}...")
                else:  # Real icon
                    try:
                        # Create a frame for the icon and text
                        item_frame = ttk.Frame(scrollable_frame)
                        item_frame.grid(row=row, column=col, padx=5, pady=5, sticky="w")
                        
                        # Icon label
                        icon_label = tk.Label(item_frame, image=icon)
                        icon_label.pack(side=tk.LEFT, padx=(0, 5))
                        
                        # Text label
                        text_label = ttk.Label(item_frame, text=item_name[:15] + "..." if len(item_name) > 15 else item_name)
                        text_label.pack(side=tk.LEFT)
                        
                        col += 1
                        if col >= max_cols:
                            col = 0
                            row += 1
                        continue
                    except:
                        icon_label = ttk.Label(scrollable_frame, text=f"🖼️ {item_name[:20]}...")
                
                icon_label.grid(row=row, column=col, padx=5, pady=2, sticky="w")
                col += 1
                if col >= max_cols:
                    col = 0
                    row += 1
            
            canvas.pack(side="left", fill="both", expand=True)
            scrollbar.pack(side="right", fill="y")
            
            # Close button
            close_button = ttk.Button(main_frame, text="Cerrar", command=preview_window.destroy)
            close_button.pack(pady=(10, 0))
            
            # Instructions
            instructions = ttk.Label(main_frame, 
                                   text="Los iconos aparecerán como 🖼️ en los comboboxes\n(tkinter no soporta imágenes en comboboxes)", 
                                   font=("TkDefaultFont", 8), 
                                   foreground="gray")
            instructions.pack(pady=(5, 0))
            
        except Exception as e:
            messagebox.showinfo("Iconos Cargados", f"Se cargaron {loaded_count} iconos de items.\n\nLos items con iconos aparecerán marcados con 🖼️ en los comboboxes.")
    
    def load_icons_from_mods(self):
        """Load icons directly from mod JAR files"""
        loaded_count = 0
        mods_path = self.mods_folder_path.get()
        
        if not mods_path or not os.path.exists(mods_path):
            return 0
        
        try:
            # Get all JAR files in mods folder
            jar_files = [f for f in os.listdir(mods_path) if f.endswith('.jar')]
            print(f"Found {len(jar_files)} JAR files in {mods_path}")
            
            for filename in jar_files:
                jar_path = os.path.join(mods_path, filename)
                
                try:
                    with zipfile.ZipFile(jar_path, 'r') as jar:
                        # Look for texture files in assets/modid/textures/item/
                        for file_info in jar.filelist:
                            file_path = file_info.filename
                            
                            if ('assets/' in file_path and 
                                '/textures/item/' in file_path and 
                                file_path.endswith('.png')):
                                
                                # Extract mod ID and item name
                                parts = file_path.split('/')
                                if len(parts) >= 4:
                                    mod_id = parts[1]
                                    item_name = os.path.splitext(parts[-1])[0]
                                    
                                    # Find corresponding item in our mapping
                                    display_name = self.find_item_by_code(f"<item:{mod_id}:{item_name}>")
                                    
                                    if display_name:
                                        try:
                                            # Extract and process the image
                                            image_data = jar.read(file_path)
                                            image = Image.open(io.BytesIO(image_data))
                                            
                                            # Resize to our standard icon size
                                            image = image.resize(self.icon_size, Image.Resampling.LANCZOS)
                                            
                                            # Convert to PhotoImage
                                            photo_image = ImageTk.PhotoImage(image)
                                            
                                            # Store the icon
                                            self.item_icons[display_name] = photo_image
                                            loaded_count += 1
                                            
                                        except Exception as e:
                                            # If image processing fails, create placeholder
                                            placeholder = self.create_placeholder_icon(item_name)
                                            if placeholder:
                                                self.item_icons[display_name] = placeholder
                                                loaded_count += 1
                
                except Exception as e:
                    print(f"Error processing JAR {filename}: {e}")
                    continue
        
        except Exception as e:
            print(f"Error loading icons from mods: {e}")
        
        return loaded_count
    
    def find_item_by_code(self, item_code):
        """Find display name by item code"""
        for display_name, code in self.item_mapping.items():
            if code == item_code:
                return display_name
        return None
    
    def load_builtin_vanilla_icons(self):
        """Load built-in icons for vanilla items"""
        loaded_count = 0
        
        # Create simple colored icons for common vanilla items
        vanilla_icon_colors = {
            "Diamante": (185, 242, 255),  # Light blue
            "Esmeralda": (80, 220, 100),  # Green
            "Oro": (255, 215, 0),         # Gold
            "Hierro": (200, 200, 200),    # Silver
            "Carbón": (50, 50, 50),       # Dark gray
            "Redstone": (255, 0, 0),      # Red
            "Lapislázuli": (70, 130, 180), # Steel blue
            "Cuarzo": (240, 240, 240),    # White
            "Cobre": (184, 115, 51),      # Copper color
            "Netherita": (100, 50, 100),  # Dark purple
        }
        
        for item_name in self.item_mapping.keys():
            if item_name and item_name != "Vacío" and item_name not in self.item_icons:
                # Check if it's a vanilla item (no mod prefix in parentheses)
                if not any(mod in item_name for mod in ["(Thermal)", "(Tinkers)", "(AE2)", "(Mekanism)", "(Create)", "(IE)", "(Botania)", "(EIO)", "(AA)", "(IF)", "(JEI)"]):
                    
                    # Find matching color
                    color = (150, 150, 150)  # Default gray
                    for keyword, item_color in vanilla_icon_colors.items():
                        if keyword.lower() in item_name.lower():
                            color = item_color
                            break
                    
                    # Create colored icon
                    try:
                        icon = self.create_colored_icon(item_name, color)
                        if icon:
                            self.item_icons[item_name] = icon
                            loaded_count += 1
                    except Exception as e:
                        print(f"Error creating icon for {item_name}: {e}")
        
        return loaded_count
    
    def create_colored_icon(self, item_name, color):
        """Create a colored icon for an item"""
        try:
            # Create base image with the specified color
            img = Image.new('RGBA', self.icon_size, (*color, 255))
            
            # Add border
            from PIL import ImageDraw
            draw = ImageDraw.Draw(img)
            draw.rectangle([0, 0, self.icon_size[0]-1, self.icon_size[1]-1], 
                          outline=(0, 0, 0, 255), width=1)
            
            # Add first letter or symbol
            letter = item_name[0].upper() if item_name else "?"
            
            # Special symbols for certain items
            if "espada" in item_name.lower():
                letter = "⚔"
            elif "pico" in item_name.lower():
                letter = "⛏"
            elif "hacha" in item_name.lower():
                letter = "🪓"
            elif "arco" in item_name.lower():
                letter = "🏹"
            elif "poción" in item_name.lower():
                letter = "🧪"
            elif "libro" in item_name.lower():
                letter = "📖"
            
            # Try to use a font
            try:
                from PIL import ImageFont
                font = ImageFont.truetype("arial.ttf", 14)
            except:
                font = ImageFont.load_default()
            
            # Calculate text position
            bbox = draw.textbbox((0, 0), letter, font=font)
            text_width = bbox[2] - bbox[0]
            text_height = bbox[3] - bbox[1]
            x = (self.icon_size[0] - text_width) // 2
            y = (self.icon_size[1] - text_height) // 2
            
            # Draw text with shadow for better visibility
            draw.text((x+1, y+1), letter, fill=(0, 0, 0, 128), font=font)  # Shadow
            draw.text((x, y), letter, fill=(255, 255, 255, 255), font=font)  # Main text
            
            return ImageTk.PhotoImage(img)
            
        except Exception as e:
            print(f"Error creating colored icon: {e}")
            return None
    
    def get_item_icon(self, item_name):
        """Get icon for an item"""
        try:
            # Check if already cached
            if item_name in self.item_icons:
                return self.item_icons[item_name]
            
            # Get minecraft item code
            item_code = self.item_mapping.get(item_name, "")
            if not item_code:
                return None
            
            # Extract item ID from code like <item:minecraft:diamond>
            if "<item:" in item_code and ">" in item_code:
                item_id = item_code.split(":")[2].split(">")[0]
                namespace = item_code.split(":")[1]
                
                # Try to get icon from online source
                icon = self.download_item_icon(namespace, item_id)
                if icon:
                    return icon
            
            return None
            
        except Exception as e:
            print(f"Error getting icon for {item_name}: {e}")
            return None
    
    def download_item_icon(self, namespace, item_id):
        """Create icon from local sources (no internet download)"""
        try:
            # For vanilla items, create colored icons
            if namespace == "minecraft":
                return self.create_colored_icon_by_id(item_id)
            
            # For mod items, create placeholder
            return self.create_placeholder_icon(item_id)
            
        except Exception as e:
            print(f"Error creating icon for {namespace}:{item_id}: {e}")
            return None
    
    def create_colored_icon_by_id(self, item_id):
        """Create a colored icon based on item ID"""
        # Color mapping for common vanilla items
        item_colors = {
            "diamond": (185, 242, 255),
            "emerald": (80, 220, 100),
            "gold_ingot": (255, 215, 0),
            "iron_ingot": (200, 200, 200),
            "coal": (50, 50, 50),
            "redstone": (255, 0, 0),
            "lapis_lazuli": (70, 130, 180),
            "quartz": (240, 240, 240),
            "copper_ingot": (184, 115, 51),
            "netherite_ingot": (100, 50, 100),
        }
        
        color = item_colors.get(item_id, (150, 150, 150))
        return self.create_colored_icon(item_id, color)
    
    def create_placeholder_icon(self, item_id):
        """Create a placeholder icon for items without available icons"""
        try:
            # Create a simple colored square as placeholder
            img = Image.new('RGBA', self.icon_size, (100, 100, 100, 255))
            
            # Add first letter of item name
            from PIL import ImageDraw, ImageFont
            draw = ImageDraw.Draw(img)
            
            # Try to use a font, fallback to default if not available
            try:
                font = ImageFont.truetype("arial.ttf", 16)
            except:
                font = ImageFont.load_default()
            
            # Get first letter
            letter = item_id[0].upper() if item_id else "?"
            
            # Calculate text position to center it
            bbox = draw.textbbox((0, 0), letter, font=font)
            text_width = bbox[2] - bbox[0]
            text_height = bbox[3] - bbox[1]
            x = (self.icon_size[0] - text_width) // 2
            y = (self.icon_size[1] - text_height) // 2
            
            draw.text((x, y), letter, fill=(255, 255, 255, 255), font=font)
            
            return ImageTk.PhotoImage(img)
            
        except Exception as e:
            print(f"Error creating placeholder icon: {e}")
            return None
    
    def load_text_icons(self):
        """Load text-based icons as fallback"""
        # Create text-based icons for common items
        text_icons = {
            "Diamante": "💎",
            "Esmeralda": "💚", 
            "Oro": "🟨",
            "Hierro": "⚪",
            "Carbón": "⚫",
            "Redstone": "🔴",
            "Lapislázuli": "🔵",
            "Cuarzo": "⚪",
            "Madera": "🟫",
            "Piedra": "⬜",
            "Agua": "💧",
            "Lava": "🔥",
            "Espada": "⚔️",
            "Pico": "⛏️",
            "Hacha": "🪓",
            "Pala": "🔨",
            "Arco": "🏹",
            "Flecha": "➡️",
            "Escudo": "🛡️",
            "Armadura": "👕",
            "Casco": "⛑️",
            "Botas": "👢",
            "Comida": "🍖",
            "Pan": "🍞",
            "Manzana": "🍎",
            "Zanahoria": "🥕",
            "Trigo": "🌾",
            "Semilla": "🌱",
            "Huevo": "🥚",
            "Leche": "🥛",
            "Poción": "🧪",
            "Libro": "📖",
            "Papel": "📄",
            "Mapa": "🗺️",
            "Brújula": "🧭",
            "Reloj": "🕐",
            "Antorcha": "🕯️",
            "Cofre": "📦",
            "Horno": "🔥",
            "Mesa": "📋",
            "Cama": "🛏️",
            "Puerta": "🚪",
            "Escalera": "🪜",
            "Valla": "🚧",
            "Cristal": "🔮",
            "Espejo": "🪞",
            "Campana": "🔔",
            "Nota": "🎵",
            "Disco": "💿",
            "Pintura": "🖼️",
            "Bandera": "🏳️",
            "Fuego": "🔥",
            "Nieve": "❄️",
            "Hielo": "🧊",
            "Bola": "⚪",
            "Bloque": "🟫",
            "Arena": "🏖️",
            "Grava": "🪨",
            "Obsidiana": "⬛",
            "Bedrock": "🔳",
            "Tnt": "💥",
            "Slime": "🟢",
            "Ender": "🟣",
            "Nether": "🔴",
            "Portal": "🌀",
            "Estrella": "⭐",
            "Corazón": "❤️",
            "Hueso": "🦴",
            "Caña": "🎣",
            "Silla": "💺",
            "Barco": "⛵",
            "Carro": "🛒",
            "Rieles": "🛤️",
            "Pistón": "🔧",
            "Repetidor": "🔄",
            "Comparador": "⚖️",
            "Palanca": "🎚️",
            "Botón": "🔘",
            "Placa": "📋",
            "Antorcha": "🕯️",
            "Linterna": "🏮",
            "Escalera": "🪜",
            "Losa": "🧱",
            "Valla": "🚧",
            "Puerta": "🚪",
            "Trampilla": "🪟",
            "Compuerta": "🚧",
            "Terracota": "🏺",
            "Ladrillo": "🧱",
            "Prismarina": "🌊",
            "Purpur": "🟣",
            "Esponja": "🧽"
        }
        
        # Apply text icons to item names
        for item_name in self.item_mapping.keys():
            if item_name and item_name != "Vacío":
                # Find matching emoji based on keywords in item name
                emoji = "📦"  # Default emoji
                for keyword, icon in text_icons.items():
                    if keyword.lower() in item_name.lower():
                        emoji = icon
                        break
                
                # Store the emoji as a "text icon"
                self.item_icons[item_name] = emoji
        
        # Update comboboxes with text icons
        self.update_all_comboboxes_with_text_icons()
        messagebox.showinfo("Iconos de Texto", f"Se agregaron iconos de texto para {len(text_icons)} tipos de items.")
    
    def update_all_comboboxes_with_text_icons(self):
        """Update comboboxes to show text icons"""
        # Create display names with emojis
        display_items = []
        for item_name in self.item_mapping.keys():
            if item_name and item_name != "Vacío":
                emoji = self.item_icons.get(item_name, "📦")
                display_name = f"{emoji} {item_name}"
                display_items.append(display_name)
            else:
                display_items.append(item_name)
        
        # Update all comboboxes
        if hasattr(self, 'output_combo'):
            self.output_combo['values'] = display_items
        
        if hasattr(self, 'input_combo'):
            self.input_combo['values'] = display_items
        
        if hasattr(self, 'grid_combos'):
            for row in self.grid_combos:
                for combo in row:
                    combo['values'] = display_items
    
    def load_script(self):
        """Load and parse the selected script"""
        script_path = self.current_script_path.get()
        if not script_path or not os.path.exists(script_path):
            return
        
        try:
            with open(script_path, 'r', encoding='utf-8') as f:
                self.script_content = f.read()
            
            self.parse_recipes()
            self.update_recipe_list()
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load script: {str(e)}")
    
    def parse_recipes(self):
        """Parse existing recipes from the script content"""
        self.recipes = []
        
        # Parse craftingTable.addShaped recipes (with or without quantity)
        crafting_pattern = r'craftingTable\.addShaped\(\s*"([^"]+)"\s*,\s*(<[^>]+>(?:\s*\*\s*\d+)?)\s*,\s*\[(.*?)\]\s*\);'
        crafting_matches = re.finditer(crafting_pattern, self.script_content, re.DOTALL)
        
        for match in crafting_matches:
            recipe_name = match.group(1)
            output_item = match.group(2)
            pattern_str = match.group(3)
            
            # Parse quantity if present
            quantity = "1"
            if " * " in output_item:
                output_item, quantity = output_item.split(" * ")
                quantity = quantity.strip()
                output_item = output_item.strip()
            
            # Parse the 3x3 pattern
            pattern_lines = []
            lines = re.findall(r'\[(.*?)\]', pattern_str)
            
            for line in lines:
                items = []
                # Split by comma and clean up
                parts = [part.strip() for part in line.split(',')]
                for part in parts:
                    if part.startswith('<') and part.endswith('>'):
                        items.append(part)
                    else:
                        items.append("")  # Empty slot
                pattern_lines.append(items)
            
            # Ensure we have a 3x3 pattern
            while len(pattern_lines) < 3:
                pattern_lines.append(["", "", ""])
            
            for line in pattern_lines:
                while len(line) < 3:
                    line.append("")
            
            recipe = {
                'name': recipe_name,
                'output': output_item,
                'quantity': quantity,
                'pattern': pattern_lines,
                'type': 'craftingTable'
            }
            
            self.recipes.append(recipe)
        
        # Parse furnace recipes
        furnace_pattern = r'furnace\.addRecipe\(\s*"([^"]+)"\s*,\s*(<[^>]+>(?:\s*\*\s*\d+)?)\s*,\s*(<[^>]+>)\s*,\s*([\d.]+)\s*,\s*(\d+)\s*\);'
        furnace_matches = re.finditer(furnace_pattern, self.script_content)
        
        for match in furnace_matches:
            recipe_name = match.group(1)
            output_item = match.group(2)
            input_item = match.group(3)
            experience = match.group(4)
            cook_time = match.group(5)
            
            # Parse quantity if present
            quantity = "1"
            if " * " in output_item:
                output_item, quantity = output_item.split(" * ")
                quantity = quantity.strip()
                output_item = output_item.strip()
            
            recipe = {
                'name': recipe_name,
                'output': output_item,
                'quantity': quantity,
                'input': input_item,
                'experience': experience,
                'cook_time': cook_time,
                'type': 'furnace'
            }
            
            self.recipes.append(recipe)
        
        # Parse other recipe types (blastFurnace, smoker, campfire, stoneCutter)
        other_types = ['blastFurnace', 'smoker', 'campfire', 'stoneCutter']
        
        for recipe_type in other_types:
            if recipe_type == 'stoneCutter':
                # stoneCutter has different syntax (no experience/time)
                pattern = rf'{recipe_type}\.addRecipe\(\s*"([^"]+)"\s*,\s*(<[^>]+>(?:\s*\*\s*\d+)?)\s*,\s*(<[^>]+>)\s*\);'
            else:
                # furnace-like syntax
                pattern = rf'{recipe_type}\.addRecipe\(\s*"([^"]+)"\s*,\s*(<[^>]+>(?:\s*\*\s*\d+)?)\s*,\s*(<[^>]+>)\s*,\s*([\d.]+)\s*,\s*(\d+)\s*\);'
            
            matches = re.finditer(pattern, self.script_content)
            
            for match in matches:
                recipe_name = match.group(1)
                output_item = match.group(2)
                input_item = match.group(3)
                
                # Parse quantity if present
                quantity = "1"
                if " * " in output_item:
                    output_item, quantity = output_item.split(" * ")
                    quantity = quantity.strip()
                    output_item = output_item.strip()
                
                recipe = {
                    'name': recipe_name,
                    'output': output_item,
                    'quantity': quantity,
                    'input': input_item,
                    'type': recipe_type
                }
                
                if recipe_type != 'stoneCutter':
                    recipe['experience'] = match.group(4)
                    recipe['cook_time'] = match.group(5)
                
                self.recipes.append(recipe)
    
    def update_recipe_list(self):
        """Update the recipe listbox"""
        self.recipe_listbox.delete(0, tk.END)
        for recipe in self.recipes:
            self.recipe_listbox.insert(tk.END, recipe['name'])
    
    def on_recipe_select(self, event):
        """Handle recipe selection"""
        selection = self.recipe_listbox.curselection()
        if selection:
            self.selected_recipe_index = selection[0]
            self.load_recipe_to_editor(self.recipes[self.selected_recipe_index])
    
    def load_recipe_to_editor(self, recipe):
        """Load a recipe into the editor"""
        self.recipe_name_var.set(recipe['name'])
        
        # Convert output from Minecraft code to display name
        output_display = self.get_display_name(recipe['output'])
        self.output_item_var.set(output_display)
        
        # Set quantity
        quantity = recipe.get('quantity', '1')
        self.output_quantity_var.set(quantity)
        
        # Set recipe type
        recipe_type = recipe.get('type', 'craftingTable')
        type_mapping_reverse = {v: k for k, v in self.recipe_type_mapping.items()}
        spanish_type = type_mapping_reverse.get(recipe_type, 'Mesa de Crafteo')
        self.recipe_type_var.set(spanish_type)
        
        # Update interface for recipe type
        self.on_recipe_type_change()
        
        if recipe_type == 'craftingTable':
            # Load pattern into grid, converting codes to display names
            for i in range(3):
                for j in range(3):
                    if i < len(recipe['pattern']) and j < len(recipe['pattern'][i]):
                        item_code = recipe['pattern'][i][j]
                        if item_code == "<item:minecraft:air>" or item_code == "":
                            self.grid_vars[i][j].set("Vacío")
                        else:
                            item_display = self.get_display_name(item_code)
                            self.grid_vars[i][j].set(item_display)
                    else:
                        self.grid_vars[i][j].set("Vacío")
        else:
            # Load input item for other recipe types
            if 'input' in recipe:
                input_display = self.get_display_name(recipe['input'])
                self.input_item_var.set(input_display)
            
            # Load additional parameters
            if 'cook_time' in recipe:
                self.cook_time_var.set(recipe['cook_time'])
            if 'experience' in recipe:
                self.experience_var.set(recipe['experience'])
    
    def clear_editor(self):
        """Clear the recipe editor"""
        self.recipe_name_var.set("")
        self.output_item_var.set("")
        self.output_quantity_var.set("1")
        self.input_item_var.set("")
        self.cook_time_var.set("200")
        self.experience_var.set("0.1")
        
        for row in self.grid_vars:
            for var in row:
                var.set("")
        
        self.selected_recipe_index = None
    
    def new_recipe(self):
        """Create a new blank recipe for editing"""
        self.clear_editor()
        self.selected_recipe_index = None
        # Set default values to help user get started
        self.recipe_name_var.set("nueva_receta")
        messagebox.showinfo("Nueva Receta", "Editor limpio listo para crear una nueva receta.\nCompleta el nombre, item de salida y patrón, luego haz clic en 'Agregar Receta'.")
    
    def get_minecraft_code(self, display_name):
        """Convert display name to Minecraft code"""
        return self.item_mapping.get(display_name, display_name)
    
    def get_display_name(self, minecraft_code):
        """Convert Minecraft code to display name"""
        for display_name, code in self.item_mapping.items():
            if code == minecraft_code:
                return display_name
        return minecraft_code
    
    def update_code_preview(self, *args):
        """Update the code preview"""
        code = self.generate_recipe_code()
        self.code_text.delete(1.0, tk.END)
        self.code_text.insert(1.0, code)
    
    def generate_recipe_code(self):
        """Generate CraftTweaker code for the current recipe"""
        name = self.recipe_name_var.get().strip()
        output_display = self.output_item_var.get().strip()
        recipe_type_spanish = self.recipe_type_var.get()
        
        if not name or not output_display:
            return "// Por favor ingresa el nombre de la receta y el item de salida"
        
        # Convert Spanish name to CraftTweaker name
        recipe_type = self.recipe_type_mapping.get(recipe_type_spanish, "craftingTable")
        
        # Convert output to Minecraft code
        output_code = self.get_minecraft_code(output_display)
        output_quantity = self.output_quantity_var.get().strip() or "1"
        
        # Add quantity if it's more than 1
        if output_quantity != "1":
            if output_code.startswith("<item:") or output_code.startswith("<tag:"):
                output_code = f"{output_code} * {output_quantity}"
            else:
                output_code = f"{output_code} * {output_quantity}"
        
        if recipe_type == "craftingTable":
            # Build crafting table pattern
            pattern_lines = []
            for i in range(3):
                line_items = []
                for j in range(3):
                    item_display = self.grid_vars[i][j].get().strip()
                    if item_display and item_display != "Vacío":
                        item_code = self.get_minecraft_code(item_display)
                        line_items.append(item_code)
                    else:
                        line_items.append("<item:minecraft:air>")
                pattern_lines.append(f"        [{', '.join(line_items)}]")
            
            pattern_str = ",\n".join(pattern_lines)
            
            code = f'''craftingTable.addShaped("{name}",
    {output_code},
    [
{pattern_str}
    ]
);'''
            
        elif recipe_type in ["furnace", "blastFurnace", "smoker", "campfire"]:
            # Simple cooking recipes
            input_display = self.input_item_var.get().strip()
            if not input_display:
                return "// Por favor ingresa el item de entrada"
            
            input_code = self.get_minecraft_code(input_display)
            cook_time = self.cook_time_var.get().strip() or "200"
            experience = self.experience_var.get().strip() or "0.1"
            
            code = f'''{recipe_type}.addRecipe("{name}", {output_code}, {input_code}, {experience}, {cook_time});'''
            
        elif recipe_type == "stoneCutter":
            # Stone cutter recipes
            input_display = self.input_item_var.get().strip()
            if not input_display:
                return "// Por favor ingresa el item de entrada"
            
            input_code = self.get_minecraft_code(input_display)
            
            code = f'''stoneCutter.addRecipe("{name}", {output_code}, {input_code});'''
            
        elif recipe_type == "smithing":
            # Smithing table recipes (simplified)
            input_display = self.input_item_var.get().strip()
            if not input_display:
                return "// Por favor ingresa el item base"
            
            input_code = self.get_minecraft_code(input_display)
            
            code = f'''// Receta de herrería (requiere plantilla y material de mejora)
smithingTable.addTransformRecipe("{name}", {output_code}, {input_code}, <item:minecraft:netherite_upgrade_smithing_template>, <item:minecraft:netherite_ingot>);'''
            
        elif recipe_type == "brewing":
            # Brewing stand recipes
            input_display = self.input_item_var.get().strip()
            if not input_display:
                return "// Por favor ingresa la poción base"
            
            input_code = self.get_minecraft_code(input_display)
            
            code = f'''// Receta de pociones (requiere ingrediente)
brewing.addRecipe({output_code}, {input_code}, <item:minecraft:nether_wart>);'''
            
        else:
            code = "// Tipo de receta no soportado"
        
        return code
    
    def add_recipe(self):
        """Add a new recipe"""
        name = self.recipe_name_var.get().strip()
        output_display = self.output_item_var.get().strip()
        recipe_type_spanish = self.recipe_type_var.get()
        
        if not name or not output_display:
            messagebox.showwarning("Advertencia", "Por favor ingresa el nombre de la receta y el item de salida")
            return
        
        # Convert output to Minecraft code
        output_code = self.get_minecraft_code(output_display)
        output_quantity = self.output_quantity_var.get().strip() or "1"
        
        # Convert Spanish name to CraftTweaker name
        recipe_type = self.recipe_type_mapping.get(recipe_type_spanish, "craftingTable")
        
        if recipe_type == "craftingTable":
            # Build pattern, converting display names to Minecraft codes
            pattern = []
            for i in range(3):
                row = []
                for j in range(3):
                    item_display = self.grid_vars[i][j].get().strip()
                    if item_display and item_display != "Vacío":
                        item_code = self.get_minecraft_code(item_display)
                        row.append(item_code)
                    else:
                        row.append("")
                pattern.append(row)
            
            recipe = {
                'name': name,
                'output': output_code,
                'quantity': output_quantity,
                'pattern': pattern,
                'type': recipe_type
            }
        
        elif recipe_type in ["furnace", "blastFurnace", "smoker", "campfire"]:
            # Cooking recipes
            input_display = self.input_item_var.get().strip()
            if not input_display:
                messagebox.showwarning("Advertencia", "Por favor ingresa el item de entrada")
                return
            
            input_code = self.get_minecraft_code(input_display)
            cook_time = self.cook_time_var.get().strip() or "200"
            experience = self.experience_var.get().strip() or "0.1"
            
            recipe = {
                'name': name,
                'output': output_code,
                'quantity': output_quantity,
                'input': input_code,
                'experience': experience,
                'cook_time': cook_time,
                'type': recipe_type
            }
        
        elif recipe_type == "stoneCutter":
            # Stone cutter recipes
            input_display = self.input_item_var.get().strip()
            if not input_display:
                messagebox.showwarning("Advertencia", "Por favor ingresa el item de entrada")
                return
            
            input_code = self.get_minecraft_code(input_display)
            
            recipe = {
                'name': name,
                'output': output_code,
                'quantity': output_quantity,
                'input': input_code,
                'type': recipe_type
            }
        
        elif recipe_type in ["smithingTable", "brewing"]:
            # Smithing and brewing recipes
            input_display = self.input_item_var.get().strip()
            if not input_display:
                messagebox.showwarning("Advertencia", "Por favor ingresa el item de entrada")
                return
            
            input_code = self.get_minecraft_code(input_display)
            
            recipe = {
                'name': name,
                'output': output_code,
                'quantity': output_quantity,
                'input': input_code,
                'type': recipe_type
            }
        
        else:
            messagebox.showwarning("Advertencia", "Tipo de receta no soportado")
            return
        
        self.recipes.append(recipe)
        self.update_recipe_list()
        self.clear_editor()
        
        messagebox.showinfo("Éxito", "¡Receta agregada exitosamente!")
    
    def update_recipe(self):
        """Update the selected recipe"""
        if self.selected_recipe_index is None:
            messagebox.showwarning("Advertencia", "No hay receta seleccionada")
            return
        
        name = self.recipe_name_var.get().strip()
        output_display = self.output_item_var.get().strip()
        recipe_type_spanish = self.recipe_type_var.get()
        
        if not name or not output_display:
            messagebox.showwarning("Advertencia", "Por favor ingresa el nombre de la receta y el item de salida")
            return
        
        # Convert output to Minecraft code
        output_code = self.get_minecraft_code(output_display)
        output_quantity = self.output_quantity_var.get().strip() or "1"
        
        # Convert Spanish name to CraftTweaker name
        recipe_type = self.recipe_type_mapping.get(recipe_type_spanish, "craftingTable")
        
        if recipe_type == "craftingTable":
            # Build pattern, converting display names to Minecraft codes
            pattern = []
            for i in range(3):
                row = []
                for j in range(3):
                    item_display = self.grid_vars[i][j].get().strip()
                    if item_display and item_display != "Vacío":
                        item_code = self.get_minecraft_code(item_display)
                        row.append(item_code)
                    else:
                        row.append("")
                pattern.append(row)
            
            updated_recipe = {
                'name': name,
                'output': output_code,
                'quantity': output_quantity,
                'pattern': pattern,
                'type': recipe_type
            }
        
        elif recipe_type in ["furnace", "blastFurnace", "smoker", "campfire"]:
            # Cooking recipes
            input_display = self.input_item_var.get().strip()
            if not input_display:
                messagebox.showwarning("Advertencia", "Por favor ingresa el item de entrada")
                return
            
            input_code = self.get_minecraft_code(input_display)
            cook_time = self.cook_time_var.get().strip() or "200"
            experience = self.experience_var.get().strip() or "0.1"
            
            updated_recipe = {
                'name': name,
                'output': output_code,
                'quantity': output_quantity,
                'input': input_code,
                'experience': experience,
                'cook_time': cook_time,
                'type': recipe_type
            }
        
        elif recipe_type == "stoneCutter":
            # Stone cutter recipes
            input_display = self.input_item_var.get().strip()
            if not input_display:
                messagebox.showwarning("Advertencia", "Por favor ingresa el item de entrada")
                return
            
            input_code = self.get_minecraft_code(input_display)
            
            updated_recipe = {
                'name': name,
                'output': output_code,
                'quantity': output_quantity,
                'input': input_code,
                'type': recipe_type
            }
        
        elif recipe_type in ["smithingTable", "brewing"]:
            # Smithing and brewing recipes
            input_display = self.input_item_var.get().strip()
            if not input_display:
                messagebox.showwarning("Advertencia", "Por favor ingresa el item de entrada")
                return
            
            input_code = self.get_minecraft_code(input_display)
            
            updated_recipe = {
                'name': name,
                'output': output_code,
                'quantity': output_quantity,
                'input': input_code,
                'type': recipe_type
            }
        
        else:
            messagebox.showwarning("Advertencia", "Tipo de receta no soportado")
            return
        
        # Update the recipe
        self.recipes[self.selected_recipe_index] = updated_recipe
        
        self.update_recipe_list()
        messagebox.showinfo("Éxito", "¡Receta actualizada exitosamente!")
    
    def remove_recipe(self):
        """Remove the selected recipe"""
        selection = self.recipe_listbox.curselection()
        if not selection:
            messagebox.showwarning("Advertencia", "No hay receta seleccionada")
            return
        
        index = selection[0]
        recipe_name = self.recipes[index]['name']
        
        if messagebox.askyesno("Confirmar", f"¿Eliminar la receta '{recipe_name}'?"):
            del self.recipes[index]
            self.update_recipe_list()
            self.clear_editor()
            messagebox.showinfo("Éxito", "¡Receta eliminada exitosamente!")
    
    def save_script(self):
        """Save the current recipes to the script file"""
        script_path = self.current_script_path.get()
        if not script_path:
            messagebox.showwarning("Advertencia", "No hay archivo de script seleccionado")
            return
        
        try:
            # Generate the complete script content
            script_lines = [
                "// CraftTweaker Script",
                "// Generated by CraftTweaker Recipe Manager",
                "",
            ]
            
            for recipe in self.recipes:
                # Generate code for each recipe using the proper method
                recipe_code = self.generate_recipe_code_for_save(recipe)
                
                script_lines.append(recipe_code)
                script_lines.append("")
            
            # Write to file
            with open(script_path, 'w', encoding='utf-8') as f:
                f.write('\n'.join(script_lines))
            
            messagebox.showinfo("Éxito", f"Script guardado en {script_path}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al guardar el script: {str(e)}")
    
    def generate_recipe_code_for_save(self, recipe):
        """Generate CraftTweaker code for a recipe when saving"""
        try:
            name = recipe.get('name', 'unnamed_recipe')
            output = recipe.get('output', '<item:minecraft:air>')
            quantity = recipe.get('quantity', '1')
            recipe_type = recipe.get('type', 'craftingTable')
            
            # Add quantity if it's more than 1
            if quantity != "1" and quantity != "" and quantity is not None:
                if output.startswith("<item:") or output.startswith("<tag:"):
                    output_with_quantity = f"{output} * {quantity}"
                else:
                    output_with_quantity = f"{output} * {quantity}"
            else:
                output_with_quantity = output
            
            if recipe_type == "craftingTable":
                # Crafting table recipes
                if 'pattern' not in recipe:
                    return f"// Error: Receta de crafteo sin patrón - {name}"
                
                pattern_lines = []
                for i in range(3):
                    line_items = []
                    for j in range(3):
                        if i < len(recipe['pattern']) and j < len(recipe['pattern'][i]):
                            item = recipe['pattern'][i][j] if recipe['pattern'][i][j] else "<item:minecraft:air>"
                        else:
                            item = "<item:minecraft:air>"
                        line_items.append(item)
                    pattern_lines.append(f"        [{', '.join(line_items)}]")
                
                pattern_str = ",\n".join(pattern_lines)
                
                code = f'''craftingTable.addShaped("{name}",
    {output_with_quantity},
    [
{pattern_str}
    ]
);'''
                
            elif recipe_type in ["furnace", "blastFurnace", "smoker", "campfire"]:
                # Cooking recipes
                input_item = recipe.get('input', '<item:minecraft:air>')
                experience = recipe.get('experience', '0.1')
                cook_time = recipe.get('cook_time', '200')
                
                # Validate input item
                if not input_item or input_item == '<item:minecraft:air>':
                    return f"// Error: Receta de {recipe_type} sin item de entrada - {name}"
                
                code = f'''{recipe_type}.addRecipe("{name}", {output_with_quantity}, {input_item}, {experience}, {cook_time});'''
                
            elif recipe_type == "stoneCutter":
                # Stone cutter recipes
                input_item = recipe.get('input', '<item:minecraft:air>')
                
                # Validate input item
                if not input_item or input_item == '<item:minecraft:air>':
                    return f"// Error: Receta de cortapiedras sin item de entrada - {name}"
                
                code = f'''stoneCutter.addRecipe("{name}", {output_with_quantity}, {input_item});'''
                
            elif recipe_type == "smithingTable":
                # Smithing table recipes
                input_item = recipe.get('input', '<item:minecraft:air>')
                
                # Validate input item
                if not input_item or input_item == '<item:minecraft:air>':
                    return f"// Error: Receta de herrería sin item de entrada - {name}"
                
                code = f'''// Receta de herrería (requiere plantilla y material de mejora)
smithingTable.addTransformRecipe("{name}", {output_with_quantity}, {input_item}, <item:minecraft:netherite_upgrade_smithing_template>, <item:minecraft:netherite_ingot>);'''
                
            elif recipe_type == "brewing":
                # Brewing stand recipes
                input_item = recipe.get('input', '<item:minecraft:air>')
                
                # Validate input item
                if not input_item or input_item == '<item:minecraft:air>':
                    return f"// Error: Receta de pociones sin item de entrada - {name}"
                
                code = f'''// Receta de pociones (requiere ingrediente)
brewing.addRecipe({output_with_quantity}, {input_item}, <item:minecraft:nether_wart>);'''
                
            else:
                code = f"// Tipo de receta no soportado: {recipe_type} - {name}"
            
            return code
            
        except Exception as e:
            return f"// Error al generar código para receta {recipe.get('name', 'unknown')}: {str(e)}"

def main():
    root = tk.Tk()
    app = CraftTweakerManager(root)
    root.mainloop()

if __name__ == "__main__":
    main()
