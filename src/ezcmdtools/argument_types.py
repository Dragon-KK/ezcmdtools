from typing import Callable, Any
import pathlib

GenericValueType = str | int | float | pathlib.Path

class Type:
    def __init__(self, caster: Callable[[str], Any], name: str = None):
        """
        NOTE: `caster` must return `non None` casted type if possible else it must raise an Exception or return None
        """
        self.caster = caster
        self.name = name if name is not None else getattr(caster, "__qualname__", getattr(caster, "__name__", "Type"))

    def __call__(self, arg: str):
        try:
            return self.caster(arg)
        except:
            return None
        
    def __repr__(self):
        return f"<Type {self.name}>"

@Type
def String(arg: str):
    """Just a string ;)"""
    return arg

@Type
def Integer(arg: str):
    """Any integer"""
    return int(arg)

@Type
def Number(arg: str):
    """An integer or a float (It is casted to a float)"""
    return float(arg)

@Type
def Float(arg: str):
    """A float that must contain a decimal point"""
    return float(arg) if '.' in arg else None

@Type
def Path(arg: str):
    """Just a simple path vro"""
    return pathlib.Path(arg)

@Type
def ExistingPath(arg: str):
    """A path that exists already"""
    path = pathlib.Path(arg)
    return path if path.exists() else None

@Type
def ExistingDirectoryPath(arg: str):
    """A directory path that exists"""
    path = pathlib.Path(arg)
    return path if path.is_dir() else None

@Type
def ExistingFilePath(arg: str):
    """A file path that exists"""
    path = pathlib.Path(arg)
    return path if path.is_file() else None

def Enum(*names: str, case_sensitive=False):
    """
    Matches any one of the given names
    NOTE: If `case_sensitive` is set to False, then the argument is set to lower case
    """
    names = names if case_sensitive else tuple(name.lower() for name in names)
    return Type(
        lambda arg: (arg if arg in names else None) if case_sensitive else (arg.lower() if arg.lower() in names else None), 
        name="Enum" + ("(Case Sensitive)" if case_sensitive else "") + "{" + ", ".join(names) + "}"
    )
