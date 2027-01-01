"""Translate display text without changing mission identifiers or saved data."""

from contextvars import ContextVar
from functools import lru_cache
from pathlib import Path
import math

from . import glazing, view
from .saves import portray
from .settings import HIGH, RESOLUTION, SHADOWS, graded
from .stored import Stored
from .wind import MOVES

# Languages of Evisto: code given to ui.lang, name shown on the start screen.
LANGUAGES = (("en-us","English"),("fr-fr","Français"),("de-de","Deutsch"),("es-es","Español"),
             ("it-it","Italiano"),("nl-nl","Nederlands"),("pt-br","Português"))
FOLDER = Path(__file__).resolve().parents[2] / "assets" / "i18n"
LOCALE = ContextVar("wildlands_locale",default="en")


@lru_cache(maxsize=None)
def catalog(language):
    """Texts of a language, keyed by the English text. English has no file."""
    path = FOLDER / (language+".txt")
    entries = {}
    if path.is_file():
        for line in path.read_text(encoding="utf-8-sig").splitlines():
            if line.strip():
                source,target = line.split(" => ",1)
                entries[source.casefold()] = target
    return entries


def short_code(language):
    return str(language).lower()[:2]


def translate(text):
    if isinstance(text,str):
        return catalog(LOCALE.get()).get(text.casefold(),text)
    return text


def tr(text,*values):
    return translate(text).format(*(translate(value) for value in values))


class LocalizedUI:
    """Interface of one frame: translated texts, shaders of the chosen quality and what the player did."""

    def __init__(self,ui,quality=HIGH):
        self.raw,self.quality = ui,quality
        self.data = Stored(self)
        self.pressed = self.stored = False    # a button was used, something was saved

    def __getattr__(self,key):
        return getattr(self.raw,key)

    def set_language(self,code):
        self.raw.lang = code

    def label(self,text,*args,**kwargs):
        return self.raw.label(translate(text),*args,**kwargs)

    def text(self,text,*args,**kwargs):
        return self.raw.text(translate(text),*args,**kwargs)

    def toast(self,text,*args,**kwargs):
        return self.raw.toast(translate(text),*args,**kwargs)

    def button(self,text,*args,**kwargs):
        used = self.raw.button(translate(text),*args,**kwargs)
        self.pressed = self.pressed or bool(used)
        return used

    @staticmethod
    def facing(draw,eye):
        """A ball of light, turned to the camera."""
        x,y,z = (a-b for a,b in zip(eye,draw["at"]))
        yaw,pitch = math.atan2(x,z),-math.atan2(y,math.hypot(x,z))
        return {**{key:value for key,value in draw.items() if key!="glow"},"turn":(yaw/math.tau,pitch/math.tau,0)}

    def scene3d(self,draws,**kwargs):
        draws = [self.facing(draw,kwargs["eye"]) if isinstance(draw,dict) and "glow" in draw else draw
                 for draw in draws]
        if kwargs.get("hover"):                # only the click matters: nothing to look for under the pointer
            draws = [{**(draw if isinstance(draw,dict) else {"mesh":draw}),"pick":False} for draw in draws]
        draws = glazing.layered(draws)
        sun = None
        if kwargs["shader"] in MOVES:
            kwargs["vertex"],sun = MOVES[kwargs["shader"]]
        ball = view.sunny(self.raw,kwargs["eye"],kwargs["target"],SHADOWS[self.quality]) if sun else None
        if ball:
            kwargs["light"],kwargs["shadow"] = sun,ball
        draws = view.seen(draws,kwargs["eye"],kwargs["target"],kwargs["fov"],kwargs["height"],sun,ball)
        kwargs["shader"] = graded(kwargs["shader"],self.quality)
        portray(self.raw,draws,kwargs)
        return view.KEEPER.draw(self.raw,draws,**{**kwargs,"resolution":RESOLUTION[self.quality]})

    def mesh_upload(self,vertices,*args,**kwargs):
        solid,clear = glazing.parted(vertices)
        handle = self.sent(solid or clear,*args,**kwargs)
        if clear:
            glazing.PANES[handle] = self.sent(clear) if solid else handle
        return handle

    def sent(self,vertices,*args,**kwargs):
        handle = self.raw.mesh_upload(vertices,*args,**kwargs)
        view.learn(handle,vertices)
        return handle

    def mesh_update(self,handle,vertices,*args,**kwargs):
        self.unglaze(handle)
        solid,clear = glazing.parted(vertices)
        if clear:
            glazing.PANES[handle] = self.sent(clear) if solid else handle
        view.learn(handle,solid or clear)
        return self.raw.mesh_update(handle,solid or clear,*args,**kwargs)

    def unglaze(self,handle):
        """Forget the clear faces of a mesh."""
        pane = glazing.PANES.pop(handle,handle)
        if pane != handle:
            view.BOUNDS.pop(pane,None)
            self.raw.mesh_release(pane)

    def mesh_release(self,handle):
        self.unglaze(handle)
        view.BOUNDS.pop(handle,None)
        return self.raw.mesh_release(handle)

    def combo(self,label,index,items):
        return self.raw.combo(translate(label),index,[translate(item) for item in items])
