from __future__ import annotations
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from .parser import Parser

class Helper:
    def __init__(self) -> None:
        """
        Expected help usage is...
        ./prog {help_name}
        OR
        ./prog {help_name} {group_type} {group_name} 

        NOTE: If Helper.default is not used, you may need to provide a custom Helper.help function implementation too
        """
        self._parser: Parser = None
        """NOTE: This is set automatically"""
    
    def needs_to_help(self, args: list[str]) -> bool:
        """
        The function that checks whether the Helper is required to be used
        NOTE: If the Helper is used, normal parsing is abandoned and Helper alone handles the args
        """
        return False
    
    def help(self, args: list[str]):
        """
        Provides help and usage information as required
        NOTE: We ignore the first arg as we expect that to just be the Helper invoker (The name used to call for the help utility)
        """
        print("Overload this to provide `help` functionality!")
