from kivy.app import App
from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen, FadeTransition
from kivy.properties import ObjectProperty, StringProperty, NumericProperty, ListProperty
from kivy.uix.button import Button
from kivy.core.window import Window
from kivy.animation import Animation
from kivy.uix.label import Label
from kivy.clock import Clock
from kivy.core.audio import SoundLoader
from gamelogic import JuegoAventuraBase, Jugador
import os

class HoverButton(Button):
    scale = NumericProperty(1.0)

    def __init__(self, **kwargs):
        super(HoverButton, self).__init__(**kwargs)
        Window.bind(mouse_pos=self.on_mouse_pos)

    def on_mouse_pos(self, *args):
        if not self.get_root_window():
            return
        pos = args[1]
        if self.collide_point(*self.to_widget(*pos)):
            if self.scale == 1.0:
                anim = Animation(scale=1.1, duration=0.1)
                anim.start(self)
        else:
            if self.scale > 1.0:
                anim = Animation(scale=1.0, duration=0.1)
                anim.start(self)

    def on_press(self):
        App.get_running_app().play_click()
        anim = Animation(scale=0.9, duration=0.1) + Animation(scale=1.1, duration=0.1)
        anim.start(self)

class TypewriterLabel(Label):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.full_text = ''
        self.current_text = ''
        self.char_index = 0

    def start_effect(self, full_text, speed=0.05):
        self.full_text = full_text
        self.current_text = ''
        self.char_index = 0
        Clock.unschedule(self.update_text)
        Clock.schedule_interval(self.update_text, speed)

    def update_text(self, dt):
        if self.char_index < len(self.full_text):
            self.current_text += self.full_text[self.char_index]
            self.text = self.current_text
            self.char_index += 1
        else:
            Clock.unschedule(self.update_text)

class MainMenuScreen(Screen):
    pass

class CharacterSelectionScreen(Screen):
    pass

class DifficultySelectionScreen(Screen):
    pass

class GameScreen(Screen):
    story_label = ObjectProperty(None)
    image_source = StringProperty('')
    options = ListProperty([])
    health = NumericProperty(100)
    reputation = NumericProperty(50)
    resources = NumericProperty(3)
    inventory_text = StringProperty('')
    options_grid = ObjectProperty(None)

    def on_enter(self):
        app = App.get_running_app()
        if not app.game.jugador or self.manager.current_screen.name != 'game':
            app.start_game()

        if app.game.jugador:
            self.update_node(app.game.jugador.nodo_actual)

    def update_node(self, node_id):
        app = App.get_running_app()
        node = app.game.historia.get(node_id)
        if not node:
            self.manager.current = 'main_menu'
            return

        self.story_label.start_effect(node.descripcion)
        image_path = os.path.join('imagenes', node.imagen) if node.imagen else ''
        self.image_source = image_path if os.path.exists(image_path) else 'imagenes/placeholder.png'

        self.health = app.game.jugador.salud
        self.reputation = app.game.jugador.reputacion
        self.resources = app.game.jugador.recursos
        self.inventory_text = '\\n'.join([f"- {item}" for item in app.game.jugador.inventario])

        self.options_grid.clear_widgets()
        if node.es_final:
            final_button = HoverButton(text="Volver al Menú Principal")
            final_button.bind(on_press=self.go_to_main_menu)
            self.options_grid.add_widget(final_button)
        else:
            for option in node.opciones:
                btn = HoverButton(text=option['texto'], on_press=lambda instance, o=option: self.choose_option(o))
                self.options_grid.add_widget(btn)

    def choose_option(self, option):
        app = App.get_running_app()
        current_node_id = app.game.jugador.nodo_actual

        # Guardar la decisión antes de aplicar los cambios
        app.game.jugador.guardar_decision(current_node_id, option['texto'])

        if option.get('stat'):
            app.game.jugador.modificar_stat(option['stat'], option['cambio'])
        if option.get('stat2'):
            app.game.jugador.modificar_stat(option['stat2'], option['cambio2'])
        if option.get('item'):
            app.game.jugador.agregar_item(option['item'])

        app.game.jugador.nodo_actual = option['siguiente']

        self.update_node(option['siguiente'])

    def go_to_main_menu(self, instance):
        self.manager.current = 'main_menu'

class HistoryScreen(Screen):
    history_text = StringProperty('')

    def on_enter(self, *args):
        app = App.get_running_app()
        self.history_text = app.get_formatted_history()

from kivy.uix.popup import Popup

class RobinsApp(App):
    character = StringProperty('jason')
    difficulty = StringProperty('facil')
    click_sound = ObjectProperty(None)

    def build(self):
        self.game = JuegoAventuraBase()
        self.click_sound = SoundLoader.load('audio/click.wav')
        sm = ScreenManager(transition=FadeTransition(duration=0.5))
        sm.add_widget(MainMenuScreen(name='main_menu'))
        sm.add_widget(CharacterSelectionScreen(name='character_selection'))
        sm.add_widget(DifficultySelectionScreen(name='difficulty_selection'))
        sm.add_widget(GameScreen(name='game'))
        sm.add_widget(HistoryScreen(name='history'))
        return sm

    def play_click(self):
        if self.click_sound:
            self.click_sound.play()

    def start_game(self):
        self.game.jugador = Jugador(self.character.capitalize())
        self.game.dificultad = self.difficulty
        self.game.personaje_actual = self.character

        prefijos = {"jason": "jason", "dick": "grayson", "tim": "tim"}
        prefijo = prefijos.get(self.character, self.character)
        nodo_inicial = f"{prefijo}_{self.difficulty}_inicio"

        if nodo_inicial not in self.game.historia:
            self.root.current = 'main_menu'
            self.show_popup("Error", f"La historia para {self.character} en dificultad {self.difficulty} no está disponible.")
            self.game.jugador = None
            return

        self.game.jugador.nodo_actual = nodo_inicial

    def save_game(self):
        if self.game.jugador:
            self.game.guardar_partida()
            self.show_popup("Guardado", "Partida guardada con éxito.")
        else:
            self.show_popup("Error", "No hay partida en curso para guardar.")

    def load_game(self):
        if self.game.cargar_partida():
            self.character = self.game.personaje_actual
            self.difficulty = self.game.dificultad
            self.root.current = 'game'
            self.show_popup("Cargado", "Partida cargada con éxito.")
        else:
            self.show_popup("Error", "No se encontró un archivo de guardado.")

    def get_formatted_history(self):
        if not self.game.jugador or not self.game.jugador.decisiones:
            return "Aún no se han tomado decisiones."

        history_lines = []
        for decision in self.game.jugador.decisiones:
            node_id = decision['nodo']
            node = self.game.historia.get(node_id)

            if node:
                node_desc = node.descripcion
            else:
                node_desc = 'Escena Desconocida'

            choice_text = decision['opcion']
            history_lines.append(f"En la escena donde:\n'{node_desc.strip()}'\n\n...tú decidiste:\n'{choice_text.strip()}'")

        return "\\n" + "="*30 + "\\n\\n".join(history_lines)


    def show_popup(self, title, message):
        popup = Popup(title=title,
                      content=Label(text=message),
                      size_hint=(None, None), size=(400, 200))
        popup.open()

if __name__ == '__main__':
    RobinsApp().run()
