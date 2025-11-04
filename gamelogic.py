import json
from typing import Dict, List, Optional

# CLASES BASE (MANTIENEN LA LÓGICA ORIGINAL)

class Jugador:
    """Clase que representa al jugador y sus estadísticas"""
    def __init__(self, nombre: str):
        self.nombre = nombre
        self.salud = 100
        self.reputacion = 50
        self.recursos = 3
        self.inventario = []
        self.decisiones = []
        self.nodo_actual = "inicio"

    def agregar_item(self, item: str):
        """Agregar un item al inventario"""
        if item not in self.inventario:
            self.inventario.append(item)

    def modificar_stat(self, stat: str, cambio: int):
        """Modificar una estadística del jugador"""
        if stat == "salud":
            self.salud = max(0, min(100, self.salud + cambio))
        elif stat == "reputacion":
            self.reputacion = max(0, min(100, self.reputacion + cambio))
        elif stat == "recursos":
            self.recursos = max(0, self.recursos + cambio)

    def guardar_decision(self, nodo: str, eleccion: str):
        """Guardar una decisión tomada"""
        self.decisiones.append({"nodo": nodo, "opcion": eleccion})


class Personaje:
    """Clase para personajes no jugables (PNJ)"""
    def __init__(self, nombre: str, dialogo_inicial: str):
        self.nombre = nombre
        self.dialogo_inicial = dialogo_inicial
        self.dialogos = {}


class NodoHistoria:
    """Clase que representa un nodo de la historia"""
    def __init__(self, id: str, titulo: str, descripcion: str, imagen: str = ""):
        self.id = id
        self.titulo = titulo
        self.descripcion = descripcion
        self.imagen = imagen
        self.opciones = []
        self.es_final = False

    def agregar_opcion(self, texto: str, nodo_siguiente: str,
                       stat: Optional[str] = None, cambio: int = 0,
                       stat2: Optional[str] = None, cambio2: int = 0,
                       item: Optional[str] = None):
        """Agregar una opción de decisión"""
        self.opciones.append({
            "texto": texto,
            "siguiente": nodo_siguiente,
            "stat": stat,
            "cambio": cambio,
            "stat2": stat2,
            "cambio2": cambio2,
            "item": item
        })

class JuegoAventuraBase:
    """Clase base con toda la lógica del juego (sin interfaz)"""
    def __init__(self):
        self.jugador = None
        self.dificultad = None
        self.personaje_actual = None
        self.historia: Dict[str, NodoHistoria] = {}
        self.personajes = {}
        self.inicializar_personajes()
        self.inicializar_historias_jason()
        self.inicializar_historias_dick()
        self.inicializar_historias_tim()


    def inicializar_personajes(self):
        """Crear los personajes del juego"""
        self.personajes["batman"] = Personaje("Batman", "La justicia de Gotham requiere más que fuerza bruta.")
        self.personajes["alfred"] = Personaje("Alfred", "¿Té, Maestro Jason?")
        self.personajes["joker"] = Personaje("Joker", "¡Jajajaja! ¿Vino el pequeño pájaro a jugar?")
        self.personajes["nightwing"] = Personaje("Nightwing", "Las cosas han cambiado, Bruce.")
        self.personajes["ra's al ghul"] = Personaje("Ra's al Ghul", "Detective, el Pozo de Lázaro ofrece una segunda oportunidad.")

    def inicializar_historias_jason(self):
        # MODO FÁCIL: EL SEGUNDO ROBIN
        jason_inicio = NodoHistoria("jason_facil_inicio", "CRIME ALLEY - EL ENCUENTRO", "Gotham City, hace años...", "crime_alley.png")
        jason_inicio.agregar_opcion("Intentar huir corriendo", "jason_facil_huida", stat="recursos", cambio=-1)
        jason_inicio.agregar_opcion("Enfrentarlo con valentía", "jason_facil_confrontacion", stat="reputacion", cambio=10)
        self.historia["jason_facil_inicio"] = jason_inicio
        jason_huida = NodoHistoria("jason_facil_huida", "LA PERSECUCIÓN", "Corres con todas tus fuerzas...", "batman_chase.png")
        jason_huida.agregar_opcion("Aceptar su ayuda", "jason_facil_entrenamiento")
        self.historia["jason_facil_huida"] = jason_huida
        jason_confrontacion = NodoHistoria("jason_facil_confrontacion", "VALENTÍA RECONOCIDA", "Te plantas frente al Caballero Oscuro...", "jason_valiente.png")
        jason_confrontacion.agregar_opcion("Aceptar", "jason_facil_entrenamiento")
        self.historia["jason_facil_confrontacion"] = jason_confrontacion
        jason_entrenamiento = NodoHistoria("jason_facil_entrenamiento", "LA CUEVA DEL MURCIÉLAGO", "La Batcueva te deja sin aliento...", "batcave.png")
        jason_entrenamiento.agregar_opcion("Continuar", "jason_facil_final")
        self.historia["jason_facil_entrenamiento"] = jason_entrenamiento
        jason_final_facil = NodoHistoria("jason_facil_final", "EL SEGUNDO ROBIN - FINAL", "Han pasado dos años...", "final_robin.png")
        jason_final_facil.es_final = True
        self.historia["jason_facil_final"] = jason_final_facil

        # MODO NORMAL: UNA MUERTE EN LA FAMILIA
        jason_inicio_normal = NodoHistoria("jason_normal_inicio", "GOTHAM - DOS AÑOS DESPUÉS", "Eres Robin desde hace dos años...", "robin_oscuro.png")
        jason_inicio_normal.agregar_opcion("Defender tus métodos", "jason_normal_defensa", stat="reputacion", cambio=-15)
        jason_inicio_normal.agregar_opcion("Prometer cambiar", "jason_normal_promesa", stat="reputacion", cambio=5)
        self.historia["jason_normal_inicio"] = jason_inicio_normal
        jason_defensa = NodoHistoria("jason_normal_defensa", "EL ARGUMENTO", "'¡Ese tipo vendía drogas a niños!'...", "normal_argumento.png")
        jason_defensa.agregar_opcion("Ir a Etiopía solo", "jason_normal_etiopia_solo")
        self.historia["jason_normal_defensa"] = jason_defensa
        jason_promesa = NodoHistoria("jason_normal_promesa", "INTENTANDO CAMBIAR", "Prometes ser menos brutal...", "normal_promesa.png")
        jason_promesa.agregar_opcion("Confiar en Batman", "jason_normal_confianza")
        self.historia["jason_normal_promesa"] = jason_promesa
        jason_confianza = NodoHistoria("jason_normal_confianza", "DECISIÓN CORRECTA", "Le muestras el mensaje a Batman...", "batman_jason.png")
        jason_confianza.agregar_opcion("Viajar a Etiopía con Batman", "jason_normal_final_salvado")
        self.historia["jason_normal_confianza"] = jason_confianza
        jason_etiopia_solo = NodoHistoria("jason_normal_etiopia_solo", "SOLO EN TIERRA EXTRANJERA", "Etiopía. El calor es sofocante...", "etiopia.png")
        jason_etiopia_solo.agregar_opcion("Enfrentar al Joker", "jason_normal_final_tragico")
        self.historia["jason_normal_etiopia_solo"] = jason_etiopia_solo
        jason_final_salvado = NodoHistoria("jason_normal_final_salvado", "SALVADO A TIEMPO", "Batman y tú llegan juntos...", "final_salvado.png")
        jason_final_salvado.es_final = True
        self.historia["jason_normal_final_salvado"] = jason_final_salvado
        jason_final_tragico = NodoHistoria("jason_normal_final_tragico", "MUERTE EN LA FAMILIA - FINAL TRÁGICO", "El almacén explota...", "final_tragico.png")
        jason_final_tragico.es_final = True
        self.historia["jason_normal_final_tragico"] = jason_final_tragico

        # MODO DIFÍCIL: BAJO LA CAPUCHA ROJA
        jason_inicio_dificil = NodoHistoria("jason_dificil_inicio", "EL REGRESO", "Años después de tu muerte...", "red_hood.png")
        jason_inicio_dificil.agregar_opcion("Comenzar tu campaña contra el crimen", "jason_dificil_primera_victima")
        jason_inicio_dificil.agregar_opcion("Confrontar a Batman primero", "jason_dificil_confrontacion_temprana")
        self.historia["jason_dificil_inicio"] = jason_inicio_dificil
        jason_primera_victima = NodoHistoria("jason_dificil_primera_victima", "CONTROL DEL CRIMEN", "Tomas control de las bandas...", "red_hood_control.png")
        jason_primera_victima.agregar_opcion("Enfrentar a Máscara Negra", "jason_dificil_mascara_negra")
        self.historia["jason_dificil_primera_victima"] = jason_primera_victima
        jason_confrontacion_temprana = NodoHistoria("jason_dificil_confrontacion_temprana", "REUNIÓN FAMILIAR", "Interrumpes a Batman en una patrulla...", "red_hood_batman.png")
        jason_confrontacion_temprana.agregar_opcion("Exigir respuestas", "jason_dificil_respuestas")
        self.historia["jason_dificil_confrontacion_temprana"] = jason_confrontacion_temprana
        jason_mascara_negra = NodoHistoria("jason_dificil_mascara_negra", "GUERRA DE GANGS", "La guerra contra Máscara Negra es brutal...", "gang_war.png")
        jason_mascara_negra.agregar_opcion("Capturar al Joker", "jason_dificil_captura_joker")
        self.historia["jason_dificil_mascara_negra"] = jason_mascara_negra
        jason_respuestas = NodoHistoria("jason_dificil_respuestas", "POR QUÉ SIGUE VIVO", "'¿Por qué no lo mataste?'...", "why_is_he_alive.png")
        jason_respuestas.agregar_opcion("Forzar la decisión final", "jason_dificil_captura_joker")
        self.historia["jason_dificil_respuestas"] = jason_respuestas
        jason_captura_joker = NodoHistoria("jason_dificil_captura_joker", "LA DECISIÓN FINAL", "Tienes al Joker a punta de pistola...", "joker_captured.png")
        jason_captura_joker.agregar_opcion("Matar al Joker", "jason_dificil_final_venganza")
        jason_captura_joker.agregar_opcion("Perdonar, pero no olvidar", "jason_dificil_final_redencion")
        self.historia["jason_dificil_captura_joker"] = jason_captura_joker
        jason_final_venganza = NodoHistoria("jason_dificil_final_venganza", "JUSTICIA, NO VENGANZA - FINAL", "Aprietas el gatillo...", "red_hood_justice.png")
        jason_final_venganza.es_final = True
        self.historia["jason_dificil_final_venganza"] = jason_final_venganza
        jason_final_redencion = NodoHistoria("jason_dificil_final_redencion", "UN NUEVO CAMINO - FINAL", "Bajas el arma...", "red_hood_redemption.png")
        jason_final_redencion.es_final = True
        self.historia["jason_dificil_final_redencion"] = jason_final_redencion

    def inicializar_historias_dick(self):
        # MODO FÁCIL: EL CHICO MARAVILLA
        dick_inicio = NodoHistoria("dick_facil_inicio", "HALY'S CIRCUS - LA TRAGEDIA", "El trueno y la lluvia golpean la carpa...", "circus_tragedy.png")
        dick_inicio.agregar_opcion("Investigar la muerte de tus padres", "dick_facil_investigacion")
        self.historia["dick_facil_inicio"] = dick_inicio
        dick_investigacion = NodoHistoria("dick_facil_investigacion", "LA PROMESA", "Bruce Wayne te adopta...", "wayne_manor.png")
        dick_investigacion.agregar_opcion("Aceptar el manto de Robin", "dick_facil_robin")
        self.historia["dick_facil_investigacion"] = dick_investigacion
        dick_robin = NodoHistoria("dick_facil_robin", "EL DÚO DINÁMICO", "Tu primera noche como Robin...", "dynamic_duo.png")
        dick_robin.agregar_opcion("Detener a Tony Zucco", "dick_facil_final")
        self.historia["dick_facil_robin"] = dick_robin
        dick_final_facil = NodoHistoria("dick_facil_final", "EL PRIMER ROBIN - FINAL", "Años de lucha contra el crimen...", "nightwing_origins.png")
        dick_final_facil.es_final = True
        self.historia["dick_facil_final"] = dick_final_facil

        # MODO NORMAL: EL NACIMIENTO DE NIGHTWING
        dick_inicio_normal = NodoHistoria("dick_normal_inicio", "CONFLICTO CON BATMAN", "Años como Robin te han cambiado...", "robin_conflict.png")
        dick_inicio_normal.agregar_opcion("Dejar el manto de Robin", "dick_normal_dejar_robin")
        self.historia["dick_normal_inicio"] = dick_inicio_normal
        dick_dejar_robin = NodoHistoria("dick_normal_dejar_robin", "BLÜDHAVEN", "Te mudas a Blüdhaven...", "bludhaven.png")
        dick_dejar_robin.agregar_opcion("Crear una nueva identidad", "dick_normal_nightwing")
        self.historia["dick_normal_dejar_robin"] = dick_dejar_robin
        dick_nightwing = NodoHistoria("dick_normal_nightwing", "EL PROTECTOR DE BLÜDHAVEN", "Como Nightwing, te enfrentas a Blockbuster...", "nightwing_fight.png")
        dick_nightwing.agregar_opcion("Liderar a los Titanes", "dick_normal_final")
        self.historia["dick_normal_nightwing"] = dick_nightwing
        dick_final_normal = NodoHistoria("dick_normal_final", "EL HÉROE INDEPENDIENTE - FINAL", "Has forjado tu propio camino...", "nightwing_leader.png")
        dick_final_normal.es_final = True
        self.historia["dick_normal_final"] = dick_final_normal

        # MODO DIFÍCIL: EL MANTO DEL MURCIÉLAGO
        dick_inicio_dificil = NodoHistoria("dick_dificil_inicio", "LA CAÍDA DE BATMAN", "Bruce ha desaparecido...", "batman_down.png")
        dick_inicio_dificil.agregar_opcion("Asumir el manto de Batman", "dick_dificil_nuevo_batman")
        self.historia["dick_dificil_inicio"] = dick_inicio_dificil
        dick_nuevo_batman = NodoHistoria("dick_dificil_nuevo_batman", "UN NUEVO BATMAN", "Con Damian Wayne como Robin...", "new_batman_robin.png")
        dick_nuevo_batman.agregar_opcion("Enfrentar al Profesor Pyg", "dick_dificil_pyg")
        self.historia["dick_dificil_nuevo_batman"] = dick_nuevo_batman
        dick_pyg = NodoHistoria("dick_dificil_pyg", "TERROR EN GOTHAM", "La locura del Profesor Pyg amenaza la ciudad...", "professor_pyg.png")
        dick_pyg.agregar_opcion("Salvar a Gotham a tu manera", "dick_dificil_final")
        self.historia["dick_dificil_pyg"] = dick_pyg
        dick_final_dificil = NodoHistoria("dick_dificil_final", "EL LEGADO CONTINÚA - FINAL", "Demuestras ser un digno sucesor...", "legacy_continues.png")
        dick_final_dificil.es_final = True
        self.historia["dick_dificil_final"] = dick_final_dificil

    def inicializar_historias_tim(self):
        # MODO FÁCIL: EL JOVEN DETECTIVE
        tim_inicio = NodoHistoria("tim_facil_inicio", "EL JOVEN DETECTIVE", "Gotham City, presente...", "tim_drake_intro.png")
        tim_inicio.agregar_opcion("Descubrir la identidad de Batman", "tim_facil_descubrimiento")
        self.historia["tim_facil_inicio"] = tim_inicio
        tim_descubrimiento = NodoHistoria("tim_facil_descubrimiento", "LA PRUEBA", "Te presentas ante Bruce Wayne...", "tim_confronts_bruce.png")
        tim_descubrimiento.agregar_opcion("Probar tu valía", "tim_facil_entrenamiento")
        self.historia["tim_facil_descubrimiento"] = tim_descubrimiento
        tim_entrenamiento = NodoHistoria("tim_facil_entrenamiento", "EL TERCER ROBIN", "Tu entrenamiento es riguroso...", "tim_training.png")
        tim_entrenamiento.agregar_opcion("Ganarte el traje", "tim_facil_final")
        self.historia["tim_facil_entrenamiento"] = tim_entrenamiento
        tim_final_facil = NodoHistoria("tim_facil_final", "EL MEJOR DETECTIVE - FINAL", "Te conviertes en un Robin diferente...", "tim_robin.png")
        tim_final_facil.es_final = True
        self.historia["tim_facil_final"] = tim_final_facil

        # MODO NORMAL: JUEGOS DE GUERRA
        tim_inicio_normal = NodoHistoria("tim_normal_inicio", "JUEGOS DE GUERRA", "Un plan de contingencia sale mal...", "war_games.png")
        tim_inicio_normal.agregar_opcion("Intentar controlar el caos", "tim_normal_caos")
        self.historia["tim_normal_inicio"] = tim_inicio_normal
        tim_caos = NodoHistoria("tim_normal_caos", "LA MUERTE DE SPOILER", "La violencia escala...", "spoiler_death.png")
        tim_caos.agregar_opcion("Enfrentar a Máscara Negra", "tim_normal_mascara_negra")
        self.historia["tim_normal_caos"] = tim_caos
        tim_mascara_negra = NodoHistoria("tim_normal_mascara_negra", "EL COSTO DE LA GUERRA", "La batalla final por Gotham...", "black_mask_fight.png")
        tim_mascara_negra.agregar_opcion("Vivir con las consecuencias", "tim_normal_final")
        self.historia["tim_normal_mascara_negra"] = tim_mascara_negra
        tim_final_normal = NodoHistoria("tim_normal_final", "CICATRICES DE BATALLA - FINAL", "Gotham se recupera lentamente...", "gotham_recovering.png")
        tim_final_normal.es_final = True
        self.historia["tim_normal_final"] = tim_final_normal

        # MODO DIFÍCIL: RED ROBIN
        tim_inicio_dificil = NodoHistoria("tim_dificil_inicio", "LA BÚSQUEDA DE BATMAN", "Todos creen que Bruce está muerto...", "tim_red_robin_search.png")
        tim_inicio_dificil.agregar_opcion("Buscar a Bruce por tu cuenta", "tim_dificil_busqueda")
        self.historia["tim_dificil_inicio"] = tim_inicio_dificil
        tim_busqueda = NodoHistoria("tim_dificil_busqueda", "RED ROBIN", "Adoptas la identidad de Red Robin...", "red_robin_cowl.png")
        tim_busqueda.agregar_opcion("Enfrentar a Ra's al Ghul", "tim_dificil_ras")
        self.historia["tim_dificil_busqueda"] = tim_busqueda
        tim_ras = NodoHistoria("tim_dificil_ras", "LA LIGA DE ASESINOS", "Tu búsqueda te lleva a un conflicto...", "league_of_assassins.png")
        tim_ras.agregar_opcion("Encontrar la prueba final", "tim_dificil_final")
        self.historia["tim_dificil_ras"] = tim_ras
        tim_final_dificil = NodoHistoria("tim_dificil_final", "LA FE RECOMPENSADA - FINAL", "Encuentras a Bruce perdido en el tiempo...", "bruce_found.png")
        tim_final_dificil.es_final = True
        self.historia["tim_dificil_final"] = tim_final_dificil

    def guardar_partida(self, archivo="partida_guardada.json"):
        """Guardar el estado actual del juego en un archivo JSON"""
        if not self.jugador:
            return False

        estado = {
            "nombre": self.jugador.nombre,
            "salud": self.jugador.salud,
            "reputacion": self.jugador.reputacion,
            "recursos": self.jugador.recursos,
            "inventario": self.jugador.inventario,
            "decisiones": self.jugador.decisiones,
            "nodo_actual": self.jugador.nodo_actual,
            "dificultad": self.dificultad,
            "personaje_actual": self.personaje_actual,
        }
        try:
            with open(archivo, "w") as f:
                json.dump(estado, f, indent=4)
            return True
        except IOError:
            return False

    def cargar_partida(self, archivo="partida_guardada.json"):
        """Cargar el estado del juego desde un archivo JSON"""
        try:
            with open(archivo, "r") as f:
                estado = json.load(f)

            self.jugador = Jugador(estado["nombre"])
            self.jugador.salud = estado["salud"]
            self.jugador.reputacion = estado["reputacion"]
            self.jugador.recursos = estado["recursos"]
            self.jugador.inventario = estado["inventario"]
            self.jugador.decisiones = estado["decisiones"]
            self.jugador.nodo_actual = estado["nodo_actual"]
            self.dificultad = estado["dificultad"]
            self.personaje_actual = estado.get("personaje_actual", "jason") # Default a jason si no existe
            return True
        except (IOError, KeyError):
            return False
